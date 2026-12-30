# Purpose: three agents work on the same project at the same time without stepping on each other's toes: each gets a folder and a branch of its own (git worktree). Really done. Then everything's brought together, and one collision turns up.
import subprocess, tempfile
sh = lambda c, d: subprocess.run(c, shell=True, cwd=d, capture_output=True, text=True); ID = "git -c user.name=agent -c user.email=a@example.com "
def project():
    d = tempfile.mkdtemp(); sh("git init -q -b main", d)
    for n, t in {"bill.py": "def total(items):\n    return sum(items)\n\n\ndef tax(x):\n    return x * 0.18\n", "test_bill.py": "from bill import total, tax\nassert total([1, 2]) == 3\nassert abs(tax(100) - 18) < 1e-9\n"}.items(): open(f"{d}/{n}", "w").write(t)
    sh(f"git add . && {ID} commit -qm start", d); return d
JOBS = {"rounding": ("return sum(items)", "return round(sum(items), 2)"), "tax-per-city": ("def tax(x):\n    return x * 0.18", "def tax(x, rate=0.18):\n    return x * rate"), "tax-goa": ("return x * 0.18", "return x * 0.12"), "tax-text": ("    return x * 0.18", "    # 18 percent, since 2017\n    return x * 0.18")}
def work(d, name):          # an agent in its own folder: change, test, commit
    w = f"{d}-{name}"; sh(f"git worktree add -q -b {name} {w}", d); a, b = JOBS[name]; t = open(f"{w}/bill.py").read(); open(f"{w}/bill.py", "w").write(t.replace(a, b)); ok = sh("python3 -B test_bill.py", w).returncode == 0; sh(f"{ID} commit -qam {name}", w); return ok
if __name__ == "__main__":
    d = project(); R = {n: work(d, n) for n in JOBS}; print("each in its own folder:"); [print(f"   {n:13} tests {'green' if ok else 'RED → stays outside'}") for n, ok in R.items()]
    print("\nbringing them together, one after the other, tests after each:")
    for n in [n for n in JOBS if R[n]]:
        m = sh(f"{ID} merge -q --no-edit {n}", d); t = m.returncode == 0 and sh("python3 -B test_bill.py", d).returncode == 0; print(f"   {n:13} " + ("joined, tests green" if t else "collision in the same lines → back to the agent, with the new state"))
        if not t: sh("git merge --abort", d)
    print("\nmain now:\n   " + open(f"{d}/bill.py").read().strip().replace("\n", "\n   "))
