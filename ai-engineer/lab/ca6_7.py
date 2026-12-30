# Purpose: an exam from your own history. Every commit that changes code AND tests is a task: old state + description → do the new tests go green, and do the old ones stay so? We build a small project with seven commits and let the program find the usable tasks.
import subprocess, tempfile
ID = "git -c user.name=dev -c user.email=d@example.com "; sh = lambda c, d: subprocess.run(c, shell=True, cwd=d, capture_output=True, text=True)
A = "from m import *\ndef t_sum(): assert total([1, 2]) == 3\n"; B = A + "def t_empty(): assert isinstance(total([]), float)\n"; C = B + "def t_neg(): assert total([-1, 1]) == 0\n"; D = C + "def t_none(): assert total([1, None]) == 1\n"; E = D + "def t_text(): assert total(['3']) == 3\n"
H = [("start", {"m.py": "def total(xs):\n    return sum(xs)\n", "test_m.py": A}), ("Empty list should give 0.0, not 0", {"m.py": "def total(xs):\n    return float(sum(xs))\n", "test_m.py": B}), ("Tidy up readme", {"readme.md": "hello\n"}), ("Add tests for negative numbers", {"test_m.py": C}), ("Ignore None values in the list", {"m.py": "def total(xs):\n    return float(sum(x for x in xs if x is not None))\n", "test_m.py": D}), ("Rename the variable, no new test", {"m.py": "def total(values):\n    return float(sum(x for x in values if x is not None))\n"}), ("fix", {"m.py": "def total(values):\n    return float(sum(float(x) for x in values if x is not None))\n", "test_m.py": E})]
RUN = "import test_m as t\nfor n in dir(t):\n    if n.startswith('t_'):\n        try: getattr(t, n)(); print(n, 1)\n        except Exception: print(n, 0)\n"
def results(d): r = subprocess.run(["python3", "-B", "-c", RUN], cwd=d, capture_output=True, text=True).stdout; return {l.split()[0]: l.endswith("1") for l in r.splitlines()}
if __name__ == "__main__":
    d = tempfile.mkdtemp(); sh("git init -q -b main", d)
    for m, F in H: [open(f"{d}/{n}", "w").write(t) for n, t in F.items()]; sh(f"git add -A && {ID} commit -qm '{m}'", d)
    log = [l.split(" ", 1) for l in sh("git log --reverse --format='%h %s'", d).stdout.strip().splitlines()]; print("commit                              usable as a task?")
    for (old, _), (new, msg) in zip(log, log[1:]):
        files = sh(f"git show --name-only --format= {new}", d).stdout.split(); why = "no code changed" if "m.py" not in files else "no test that shows it" if "test_m.py" not in files else None
        if not why:
            sh(f"git checkout -q {old} && git checkout -q {new} -- test_m.py", d); a = results(d); sh(f"git checkout -q -f {new}", d); b = results(d); f2p = [n for n in b if b[n] and not a.get(n)]; p2p = sum(a[n] and b.get(n, False) for n in a)
            why = None if f2p else "the new test was green before, too"
            if f2p and len(msg.split()) < 3: why = "nobody can guess the task from “" + msg + "”"
        print(f"{msg:35} " + (f"✗ {why}" if why else f"✓ must go green: {', '.join(f2p)}; must stay green: {p2p}")); sh("git checkout -q -f main", d)
