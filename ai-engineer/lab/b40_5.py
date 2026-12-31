# Purpose: step 5: common reasons for rejection, as checks a reviewer runs in the first ten minutes, on the first draft and on the final repo; then the draft's claimed score against a clean re-run, which is the rejection that hurts most: a number that isn't true.
import os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TH = os.path.join(HERE, "takehome")
def files(repo): return {f: open(os.path.join(repo, f), encoding="utf8").read() for f in sorted(os.listdir(repo)) if f.endswith((".py", ".md", ".txt"))}
def run_classify(repo, mod, text):
    code = f"import sys; sys.path.insert(0, {repo!r}); import {mod} as m; f = getattr(m, 'default', None); r = f().classify({text!r}) if f else m.classify({text!r}); print(repr(r))"
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=repo); return r.stdout.strip().splitlines()[-1] if r.returncode == 0 else f"error: {r.stderr.strip().splitlines()[-1][:60]}"
CHECKS = {
    "the stated requirement: unsure → a person": lambda F, out: "to_person" in out,
    "README has a run command": lambda F, out: bool(re.search(r"```\n(pip|python)", F.get("README.md", ""))),
    "README has results and their range": lambda F, out: bool(re.search(r"\|.*\d+(\.\d)?%.*\|", F.get("README.md", ""))) and "range" in F.get("README.md", ""),
    "README says what's missing": lambda F, out: "## Limitations" in F.get("README.md", ""),
    "tests exist": lambda F, out: any(f.startswith("test_") for f in F),
    "requirements pinned and installable": lambda F, out: bool(F.get("requirements.txt")) and all("==" in l for l in F["requirements.txt"].split()) and not re.search(r"^sklearn\b", F["requirements.txt"], re.M),
    "no absolute paths": lambda F, out: not any(re.search(r"[\"'](/Users/|/home/|[A-Z]:\\\\)", t) for t in F.values()),
    "no keys in the code": lambda F, out: not any(re.search(r"(KEY|TOKEN|SECRET)\w*\s*=\s*[\"']", t) for t in F.values()),
    "settings not chosen on the test set": lambda F, out: not any(re.search(r"for C in .*\n(.*\n){0,2}.*\btest\b", t) for f, t in F.items() if f.endswith(".py")),
    "empty message handled": lambda F, out: "to_person': True" in out and "intent': None" in out,
}
for name, repo, mod in (("first draft", os.path.join(HERE, "takehome-draft"), "solution"), ("final", TH, "triage")):
    F = files(repo)
    if name == "first draft":                                                 # it only runs once its hard-coded path is fixed by hand
        src = F["solution.py"].replace("/Users/me/Downloads/banking77/", os.path.join(TH, "data") + "/"); tmp = "/tmp/b40_draft"; os.makedirs(tmp, exist_ok=True); open(f"{tmp}/solution.py", "w").write(src)
        out = run_classify(tmp, "solution", ""); claimed = re.search(r"accuracy ([\d.]+)", subprocess.run([sys.executable, f"{tmp}/solution.py"], capture_output=True, text=True).stdout)[1]
    else: out = run_classify(repo, mod, "")
    fails = [k for k, f in CHECKS.items() if not f(F, out)]
    print(f"{name:12} {len(CHECKS) - len(fails)} of {len(CHECKS)} checks pass; empty message gives {out[:70]}")
    for k in fails: print(f"   ✗ {k}")
sys.path.insert(0, TH); from triage import dev_split, load
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
rows, test = load("train"), load("test"); tr, dev = dev_split(rows); y = [r[1] for r in test]
fit = lambda R, C: (lambda v: (v, LogisticRegression(C=C, max_iter=1000).fit(v.fit_transform([r[0] for r in R]), [r[1] for r in R])))(TfidfVectorizer(ngram_range=(1, 2)))
C = max((1, 10, 100), key=lambda C: (lambda v, m: (m.predict(v.transform([r[0] for r in dev])) == np.array([r[1] for r in dev])).mean())(*fit(tr, C)))
v, m = fit(rows, C); clean = (m.predict(v.transform([r[0] for r in test])) == np.array(y)).mean()
print(f"\nthe draft claims accuracy {float(claimed):.1%}; the same model trained without the test set, C={C} chosen on dev, scores {clean:.1%}")
print(f"the {(float(claimed) - clean) * 100:.1f}-point gap is the test set leaking into training (and into choosing C): the draft's own README calls it '99%'")
