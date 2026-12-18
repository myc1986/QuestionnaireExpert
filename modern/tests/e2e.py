"""Local integration test spanning all four repositories; synthetic data only."""
import json
import os
import subprocess
import time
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
    verified = json.loads(call(5081, "/questionnaire", {"text": "QUESTION E2E"})[1])
    assert verified["outcome"] == "verified_history" and verified["answer"] == "oui"
    assert verified["questionId"] == q["questionId"] and verified["verifiedAt"]
    unknown = json.loads(call(5081, "/questionnaire", {"text": "Une question différente"})[1])
    assert unknown["outcome"] == "pending_human" and unknown["answer"] is None
    if os.environ.get("EXPERT_E2E_PERSIST") == "1":
        processes[0].terminate()
        processes[0].wait(timeout=15)
        project_dir = server / "modern/src/Expert.Server"
        assembly = project_dir / "bin/Release/net11.0/Expert.Server.dll"
        processes[0] = subprocess.Popen(["dotnet", str(assembly)], cwd=project_dir, env=env)
        ready(5080, processes[0])
        recovered = json.loads(call(5081, "/questionnaire", {"text": "Question E2E"})[1])
        assert recovered["questionId"] == q["questionId"]
        assert recovered["outcome"] == "verified_history" and recovered["answer"] == "oui"
        print("Verified history survived API process restart")
    print("Verified history E2E across four repositories passed")
finally:
    for proc in reversed(processes):
        if proc.poll() is None:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill()
