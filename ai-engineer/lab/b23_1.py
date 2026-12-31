# Purpose: container, secrets and roles: a build folder for the assistant, a scan for secrets before anything is built, an app that refuses to start without its key and never prints it, and what two kinds of role allow.
import os, re, shutil, subprocess, sys, time, fnmatch, httpx
B = "/tmp/b23_build"; shutil.rmtree(B, ignore_errors=True); os.makedirs(B)
FILES = {
 "app.py": '''import os, sys
from fastapi import FastAPI
def key():                                                    # from the environment or a mounted secret file; never from the code
    k = os.environ.get("MODEL_API_KEY") or (open("/run/secrets/model_key").read().strip() if os.path.exists("/run/secrets/model_key") else "")
    if not k: sys.exit("MODEL_API_KEY is missing: refusing to start")
    return k
KEY = key(); app = FastAPI()
@app.get("/health")
def health(): return {"ok": True, "key": KEY[:3] + "…"}          # proves a key is there, without showing it
''',
 "requirements.txt": "fastapi==0.115.*\nuvicorn==0.32.*\nhttpx==0.27.*\n",
 "Dockerfile": '''FROM python:3.12-slim AS build
COPY requirements.txt .
RUN pip install --no-cache-dir --target /deps -r requirements.txt
FROM python:3.12-slim
RUN useradd --uid 1000 --no-create-home app
COPY --from=build /deps /deps
COPY app.py /app/
ENV PYTHONPATH=/deps
USER 1000
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["python", "-m", "uvicorn", "--app-dir", "/app", "app:app", "--host", "0.0.0.0", "--port", "8000"]
''',
 ".env": "MODEL_API_KEY=sk-live-4f9a2c81e0d7b3\n",                # left behind by a developer
 "notes.md": "To test locally: export MODEL_API_KEY=sk-live-4f9a2c81e0d7b3\n",
}
for n, t in FILES.items(): open(f"{B}/{n}", "w").write(t)
SECRET = re.compile(r"(sk-(live|proj)-[A-Za-z0-9]{6,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY)")
def scan(folder, ignore=()):
    hits = []
    for n in sorted(os.listdir(folder)):
        if any(fnmatch.fnmatch(n, p) for p in ignore): continue
        for i, line in enumerate(open(f"{folder}/{n}"), 1):
            if SECRET.search(line): hits.append(f"{n}:{i}")
    return hits
print("secrets in the build folder:", scan(B))
open(f"{B}/.dockerignore", "w").write(".env\n*.md\n")
print("after a .dockerignore (.env, *.md):", scan(B, [".env", "*.md", ".dockerignore"]) or "none")
here = os.path.dirname(os.path.abspath(__file__))
print("in this build's Terraform, first version:", [f"b23_main.tf:{i}" for i, l in enumerate(open(f"{here}/b23_main.tf"), 1) if "sk-live" in l], "← the key written into the task definition")

def start(env):
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "--app-dir", B, "app:app", "--port", "8040"], env={**os.environ, **env}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for _ in range(100):
        if p.poll() is not None: return p, p.stdout.read().strip().splitlines()[-1]
        try: return p, httpx.get("http://127.0.0.1:8040/health").json()
        except httpx.HTTPError: time.sleep(.1)
    return p, "timeout"
p, r = start({"MODEL_API_KEY": ""}); print(f"\nstarted without the key: {r}")
p, r = start({"MODEL_API_KEY": "sk-live-4f9a2c81e0d7b3"}); print(f"started with the key: /health → {r}"); p.terminate(); out = p.communicate()[0]
print(f"the key in the app's own output: {'sk-live-4f9a2c81e0d7b3' in out}")

import importlib.util
size = lambda pkg: sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(os.path.dirname(importlib.util.find_spec(pkg).origin)) for f in fs) / 2**20
print(f"\nwhat goes into the image: fastapi + starlette + pydantic + uvicorn + httpx ≈ {sum(size(p) for p in ('fastapi', 'starlette', 'pydantic', 'pydantic_core', 'uvicorn', 'httpx', 'httpcore', 'anyio')):.0f} MB; "
      f"torch alone would add {size('torch'):,.0f} MB")

ALL = [{"Action": "*", "Resource": "*"}]
EXEC = [{"Action": ["secretsmanager:GetSecretValue"], "Resource": ["secret:kaveri-assistant/model-api-key"]}, {"Action": ["logs:PutLogEvents", "logs:CreateLogStream"], "Resource": ["log:/ecs/kaveri-assistant"]},
        {"Action": ["ecr:BatchGetImage"], "Resource": ["ecr:kaveri-assistant"]}]
def allowed(policy, action, res): return any((s["Action"] == "*" or action in s["Action"]) and (s["Resource"] == "*" or res in s["Resource"]) for s in policy)
print(f"\n{'what the app tries':40} | Action *, Resource * | narrow execution role")
for a, r in (("secretsmanager:GetSecretValue", "secret:kaveri-assistant/model-api-key"), ("secretsmanager:GetSecretValue", "secret:payments/db-password"),
             ("logs:PutLogEvents", "log:/ecs/kaveri-assistant"), ("s3:DeleteBucket", "s3:kaveri-backups"), ("iam:CreateAccessKey", "iam:admin")):
    print(f"{a.split(':')[1] + ' ' + r.split(':', 1)[1].replace('kaveri-assistant/', ''):40} | {'allowed' if allowed(ALL, a, r) else 'denied':20} | {'allowed' if allowed(EXEC, a, r) else 'denied'}")
