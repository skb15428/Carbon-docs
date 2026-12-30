# Purpose: the computer dies in the middle of the work, for real. The agent saves after every step: the code as a commit, its notes as a line in a journal. The second start goes on where the first one stopped. How many steps are lost?
import json, os, subprocess, sys, tempfile, time
ID = "git -c user.name=agent -c user.email=a@example.com "; sh = lambda c, d: subprocess.run(c, shell=True, cwd=d, capture_output=True, text=True).stdout.strip()
STEPS = [f"step {i}: write part {i}" for i in range(1, 9)]
def work(d):          # one step = change files, note it down, commit both together
    sh("git reset -q --hard && git clean -qfd", d); J = f"{d}/journal.txt"; done = [json.loads(l) for l in open(J)] if os.path.exists(J) else []; print(f"   starts, finished so far: {len(done)}", flush=True)
    for i, s in enumerate(STEPS[len(done):], len(done) + 1):
        open(f"{d}/part{i}.py", "w").write(f"x = {i}\n"); time.sleep(.12); open(f"{d}/part{i}.py", "a").write("ok = True\n"); open(J, "a").write(json.dumps(dict(step=i, what=s, spent=1.2)) + "\n"); sh(f"git add -A && {ID} commit -qm 'step {i}'", d)
    print(f"   finished, ₹{sum(json.loads(l)['spent'] for l in open(J)):.1f} noted", flush=True)
if __name__ == "__main__":
    if len(sys.argv) > 1: work(sys.argv[1]); sys.exit()
    d = tempfile.mkdtemp(); sh("git init -q -b agent/task-77", d); sh(f"{ID} commit -q --allow-empty -m start", d)
    print("first start:", flush=True); p = subprocess.Popen([sys.executable, __file__, d]); ok = lambda i: os.path.exists(f"{d}/part{i}.py") and "ok" not in open(f"{d}/part{i}.py").read()
    while not ok(5): time.sleep(.01)          # in the middle of step 5 …
    p.kill(); p.wait(); n = len(sh("git log --oneline", d).splitlines()) - 1; print(f"   killed. {n} steps are saved, one file is half finished: {ok(5)}")
    print("second start:", flush=True); subprocess.run([sys.executable, __file__, d]); parts = [open(f"{d}/part{i}.py").read().count("ok") for i in range(1, 9)]; print(f"   all 8 parts complete, each written exactly once: {parts == [1] * 8}")
