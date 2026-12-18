"""Local integration test spanning all four repositories; synthetic data only."""
import json
import os
import subprocess
import time
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

root = Path(__file__).resolve().parents[2]
server = root.parent / "ProjetWCF_SystemExpertWebService"
env = dict(os.environ, ASPNETCORE_ENVIRONMENT="Development")

def call(port, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = Request(f"http://127.0.0.1:{port}{path}", data=data,
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=4) as response:
            raw = response.read()
            return response.status, raw
    except HTTPError as exc:
        return exc.code, b""

def ready(port, process):
    for _ in range(60):
        if process.poll() is not None:
            raise RuntimeError(f"Exited: {port}")
        try:
            if call(port, "/health/live")[0] == 200:
                return
        except (URLError, TimeoutError):
            time.sleep(1)
    raise RuntimeError(f"Not ready: {port}")

processes = []
fake = None
class FakeLLM(BaseHTTPRequestHandler):
    quota = False
    calls = 0
    slow = False
    def do_POST(self):
        FakeLLM.calls += 1
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert data["max_completion_tokens"] == 64
        source = json.loads(data["messages"][1]["content"])
        if FakeLLM.slow:
            time.sleep(2)
        if FakeLLM.quota:
            self.send_response(429)
            self.end_headers()
            return
        reply = json.dumps({"choices":[{"message":{"content":json.dumps({"sourceId":source["SourceId"]})}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(reply)))
        self.end_headers()
        try: self.wfile.write(reply)
        except (BrokenPipeError, ConnectionResetError): pass
try:
    for folder, project, port in [
        (server, "modern/src/Expert.Server", 5080),
        (root, "modern/src/Expert.Questionnaire", 5081),
    ]:
        project_dir = folder / project
        assembly = project_dir / "bin" / "Release" / "net11.0" / (project_dir.name + ".dll")
        proc = subprocess.Popen(["dotnet", str(assembly)], cwd=project_dir, env=env)
        processes.append(proc)
        ready(port, proc)
    assert b"Questionnaire Expert" in call(5081, "/")[1]
    status, data = call(5081, "/questionnaire", {"text": "Question E2E"})
    assert status == 200
    q = json.loads(data)
    assert q["outcome"] == "pending_human" and q["answer"] is None
    item = "/questionnaire/" + q["questionId"]
    assert call(5081, item + "/answer", {"text": "oui"})[0] == 204
    assert next(x for x in json.loads(call(5081, "/questionnaire")[1]) if x["id"] == q["questionId"])["answer"] is None
    pending = json.loads(call(5081, "/questionnaire", {"text": "QUESTION E2E"})[1])
    assert pending["outcome"] == "pending_verification" and pending["answer"] is None
    review = json.loads(call(5081, item + "/review")[1])
    assert review["candidate"] == "oui"
    assert call(5081, item + "/review", {"revision": review["revision"], "approve": True})[0] == 204
    original = json.loads(call(5081, "/questionnaire/human-fallback/" + q["humanRequestId"])[1])
    assert original["outcome"] == "resolved_human" and original["answer"] == "oui"
    verified = json.loads(call(5081, "/questionnaire", {"text": "QUESTION E2E", "locale":"fr"})[1])
    assert verified["outcome"] == "pending_human" and verified["answer"] is None
    assert verified["questionId"] == q["questionId"] and verified["humanRequestId"]
    fallback_path = "/questionnaire/human-fallback/" + verified["humanRequestId"]
    assert json.loads(call(5081, fallback_path)[1])["answer"] is None
    tasks = json.loads(call(5081, "/questionnaire/human-fallback")[1])
    task = next(t for t in tasks if t["requestId"] == verified["humanRequestId"])
    assert task["verifiedAnswer"] == "oui"
    assert call(5081, fallback_path + "/resolve", {"revision":task["verifiedRevision"]})[0] == 204
    assert json.loads(call(5081, fallback_path)[1])["answer"] == "oui"
    unknown = json.loads(call(5081, "/questionnaire", {"text": "Une question différente"})[1])
    assert unknown["outcome"] == "pending_human" and unknown["answer"] is None
    if os.environ.get("EXPERT_E2E_PERSIST") == "1":
        processes[0].terminate()
        processes[0].wait(timeout=15)
        project_dir = server / "modern/src/Expert.Server"
        assembly = project_dir / "bin/Release/net11.0/Expert.Server.dll"
        fake = ThreadingHTTPServer(("127.0.0.1", 0), FakeLLM)
        Thread(target=fake.serve_forever, daemon=True).start()
        valid_until = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        model_env = dict(env, Ai__MaximumProcessingMilliseconds="500")
        for key, value in {
          "Id":"ci-local-mock", "Model":"synthetic-model", "Endpoint":f"http://127.0.0.1:{fake.server_port}/v1/chat/completions",
          "Enabled":"true", "Local":"true", "ApprovedForHistorySelection":"true", "SupportedLocales__0":"fr",
          "MaxBillableInputTokens":"4096","MaxOutputTokens":"64","PriceValidUntil":valid_until,
          "BenchmarkValidUntil":valid_until,"Precision":"0.99","AbstentionRecall":"1","P95LatencyMs":"100",
          "MedianInputTokens":"300","MedianOutputTokens":"20"
        }.items():
            model_env["Ai__Models__0__"+key]=value
        processes[0] = subprocess.Popen(["dotnet", str(assembly)], cwd=project_dir, env=model_env)
        ready(5080, processes[0])
        recovered = json.loads(call(5081, "/questionnaire", {"text": "Question E2E", "locale":"fr"})[1])
        assert recovered["questionId"] == q["questionId"]
        assert recovered["outcome"] == "verified_history" and recovered["answer"] == "oui", recovered
        assert FakeLLM.calls == 1
        assert recovered["origin"] == "ai_from_verified_human" and recovered["sourceRevision"] == review["revision"]
        reexam = json.loads(call(5081, "/questionnaire/human-reassessment", {"questionId":recovered["questionId"],"sourceRevision":recovered["sourceRevision"]})[1])
        assert reexam["outcome"] == "pending_human" and reexam["answer"] is None
        reexam_path = "/questionnaire/human-reassessment/" + reexam["requestId"]
        assert call(5081, reexam_path+"/answer", {"text":"Nouvelle réponse de l’expert humain"})[0]==204
        waiting = json.loads(call(5081, reexam_path)[1])
        assert waiting["outcome"]=="pending_verification" and waiting["answer"] is None
        task = next(x for x in json.loads(call(5081, "/questionnaire/human-reassessment")[1]) if x["requestId"]==reexam["requestId"])
        assert call(5081,reexam_path+"/review",{"revision":str(__import__("uuid").uuid4()),"approve":True})[0]==409
        assert call(5081,reexam_path+"/review",{"revision":task["revision"],"approve":True})[0]==204
        resolved=json.loads(call(5081,reexam_path)[1])
        assert resolved["outcome"]=="resolved_human" and resolved["answer"]=="Nouvelle réponse de l’expert humain" and resolved["origin"]=="verified_human"
        assert FakeLLM.calls == 1
        FakeLLM.quota = True
        blocked = json.loads(call(5081, "/questionnaire", {"text": "QUESTION E2E","locale":"fr"})[1])
        assert blocked["reason"] == "provider_quota" and blocked["answer"] is None and blocked["humanRequestId"], blocked
        assert FakeLLM.calls == 2
        FakeLLM.quota = False
        FakeLLM.slow = True
        timed = json.loads(call(5081, "/questionnaire", {"text":"Question E2E","locale":"fr"})[1])
        assert timed["reason"]=="provider_timeout" and timed["answer"] is None and timed["humanRequestId"], timed
        assert FakeLLM.calls == 3
        print("AI disclosure, new verified human reassessment without model call, timeout fallback passed")
        print("Verified history persisted, local mocked LLM selected reference, quota fallback verified")
    print("Verified history E2E across four repositories passed")
finally:
    if fake:
        fake.shutdown()
        fake.server_close()
    for proc in reversed(processes):
        if proc.poll() is None:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill()
