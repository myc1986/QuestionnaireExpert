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
        proc = subprocess.Popen(["dotnet", "run", "--project", project,
                                 "-c", "Release", "--no-build"], cwd=folder, env=env)
        processes.append(proc)
        ready(port, proc)
    assert b"Questionnaire Expert" in call(5081, "/")[1]
    status, data = call(5081, "/questionnaire", {"text": "Question E2E"})
    assert status == 200
    q = json.loads(data)
    assert call(5081, f"/questionnaire/{q['id']}/answer", {"text": "oui"})[0] == 204
    assert json.loads(call(5081, "/questionnaire")[1])[0]["answer"] == "oui"
    assert call(5081, "/questionnaire", {"text": "QUESTION E2E"})[0] == 409
    print("Four repository E2E passed")
finally:
    for proc in reversed(processes):
        if proc.poll() is None:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill()
