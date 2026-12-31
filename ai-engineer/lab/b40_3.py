# Purpose: step 3: the README a reviewer reads first. Checks that its first screen answers what it does, how to run it, how well it works, why, and what's missing; that every number in it matches a fresh run; and that a fresh copy runs with the commands it gives.
import json, os, re, shutil, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "takehome")
readme = open(os.path.join(SRC, "README.md"), encoding="utf8").read(); lines = readme.splitlines(); first = "\n".join(lines[:40])
NEED = {"what it does, with the headline number": r"\A# .+\n\n.*\d", "a run command": r"```\n(pip|python)", "a results table": r"\| *\*?\*?[A-Z].*\| *\*?\*?\d", "decisions and why": r"## Decisions", "what didn't work": r"## What didn't work", "limitations": r"## Limitations", "next steps": r"## With more time"}
print(f"README: {len(readme.split())} words, {len(lines)} lines; the first screen is 40 lines")
for k, rx in NEED.items(): print(f"  {k:40} {'on the first screen' if re.search(rx, first) else ('further down' if re.search(rx, readme) else 'MISSING')}")
tmp = tempfile.mkdtemp(); dst = os.path.join(tmp, "takehome")
shutil.copytree(SRC, dst, ignore=shutil.ignore_patterns(".cache", "__pycache__", ".pytest_cache", "results.json"))
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
for cmd in (["python3", "eval.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider"], ["python3", "triage.py", "my card still hasn't arrived"]):
    s = time.time(); r = subprocess.run(cmd, cwd=dst, env=env, capture_output=True, text=True)
    print(f"fresh copy: {' '.join(cmd[1:]):38} exit {r.returncode}  {time.time() - s:5.0f} s  {next((l.strip() for l in r.stdout.splitlines() if '"intent"' in l), (r.stdout.strip().splitlines() or [''])[-1])[:70]}")
res = json.load(open(os.path.join(dst, "results.json"))); shutil.rmtree(tmp)
fresh = [f"{s['accuracy']:.1%}" for s in res["scores"]] + [f"{res['routing']['automatic_share']:.1%}", f"{res['routing']['automatic_accuracy']:.1%}", f"{res['routing']['to_person']:,}", str(res["routing"]["wrong_but_confident"])] + [str(round(f, 3)) for _, f in res["worst_intents"]]
print(f"numbers from the fresh run found in the README: {sum(n in readme for n in fresh)} of {len(fresh)}", "" if all(n in readme for n in fresh) else [n for n in fresh if n not in readme])
print(f"latency in the fresh run: p50 {res['latency_ms']['p50']} ms, p95 {res['latency_ms']['p95']} ms (the README says about 3 ms; speed varies between runs, so it is given roughly)")
