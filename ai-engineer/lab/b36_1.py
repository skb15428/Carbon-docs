# Purpose: step 1: choosing a repo. Five open-source projects this book used, measured from three months of their own git history: commits a week, people (not bots) who committed, how much rests on the busiest person, what the repo tells contributors, and how many test files there are.
import collections, re, subprocess
OSS, SINCE = "/home/claude/oss", "2026-10-01"
REPOS = {"llama.cpp (gguf-py)": "llama.cpp", "LangGraph": "langgraph.git", "PEFT": "peft.git", "MCP Python SDK": "python-sdk.git", "llama-cpp-python": "llama-cpp-python.git"}
git = lambda d, *a: subprocess.run(["git", "-C", f"{OSS}/{d}", *a], capture_output=True, text=True).stdout
print(f"history since {SINCE}, about 13 weeks; names are left out, only counts")
print(f"{'repo':20} {'commits':>8} {'a week':>7} {'people':>7} {'busiest':>12} {'contrib. docs':>14} {'AI rules':>9} {'Python tests':>13}")
rows = {}
for name, d in REPOS.items():
    who = [a for a in git(d, "log", f"--since={SINCE}", "--format=%an").splitlines() if not re.search(r"\[bot\]|dependabot|github-actions", a, re.I)]
    c = collections.Counter(who); top = c.most_common(1)[0][1] / len(who)
    docs = [f for f in ("CONTRIBUTING.md", "AGENTS.md", "CLAUDE.md", ".github/pull_request_template.md", ".github/PULL_REQUEST_TEMPLATE.md") if subprocess.run(["git", "-C", f"{OSS}/{d}", "cat-file", "-e", f"HEAD:{f}"], capture_output=True).returncode == 0]
    text = " ".join(git(d, "show", f"HEAD:{f}") for f in docs)
    ai = bool(re.search(r"AI[- ]generated|AI[- ]assisted|AI tools?|AI usage|use of AI|Assisted-by|coding (assistant|agent)|AI agents?", text, re.I))     # rules about contributions made with AI tools
    tests = sum(1 for f in git(d, "ls-tree", "-r", "--name-only", "HEAD").splitlines() if re.search(r"(^|/)tests?/.*test_[^/]*\.py$", f))
    rows[name] = (len(who) / 13, len(c), top, len(docs), ai, tests)
    print(f"{name:20} {len(who):8,} {len(who) / 13:7.1f} {len(c):7} {c.most_common(1)[0][1]:5} ({top:3.0%}) {len(docs):14} {'yes' if ai else 'no':>9} {tests:13}")
print("\nfor a first fix: the bug decides the repo; for a feature: pick an active repo with many people, contributor docs and tests")
quiet = min(rows, key=lambda k: rows[k][0]); busy = max(rows, key=lambda k: rows[k][1])
print(f"quietest: {quiet} ({rows[quiet][0]:.1f} commits a week, {rows[quiet][1]} people, {rows[quiet][2]:.0%} by one person): expect a slow review")
print(f"most people: {busy} ({rows[busy][1]} people, {rows[busy][0]:.0f} commits a week): fast, but strict rules for newcomers")
