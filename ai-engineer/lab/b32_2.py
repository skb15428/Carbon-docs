# Purpose: small steps with tests: the same five functions asked for all at once in one big request, one at a time, and one at a time with the failing test shown back to the model for up to three more tries. Run against the same hidden tests, six times each.
import time
from codegen import TASKS, extract, generate, run_tests
SPEC = lambda t: "Write this function. Keep the name and signature. Return only the code.\n\n" + t["spec"]
t0 = time.perf_counter(); res = {"all five in one request": [], "one at a time": [], "one at a time, tests fed back": []}; share = {k: [] for k in res}; rounds = []; same_again = fixes = 0
for seed in range(6):
    big = extract(generate("Write all five functions below in one Python file. Keep every name and signature. Return only the code.\n\n" + "\n\n".join(t["spec"] for t in TASKS.values()), seed=seed, max_tokens=1400))
    for name, t in TASKS.items():
        p, n, _ = run_tests(big, t["tests"]); res["all five in one request"].append(p == n); share["all five in one request"].append(p / n)
        code = extract(generate(SPEC(t), seed=seed)); p, n, why = run_tests(code, t["tests"]); res["one at a time"].append(p == n); share["one at a time"].append(p / n)
        tries = 1
        while p < n and tries < 4:                                             # show the model what failed, ask for a fix
            fix = (SPEC(t) + f"\n\nYour last version:\n```python\n{code}\n```\nIt fails this test: {why}\n{p} of {n} tests pass. Fix it. Return only the code.")
            new = extract(generate(fix, seed=seed * 10 + tries)); fixes += 1; same_again += new.strip() == code.strip()
            code = new; p, n, why = run_tests(code, t["tests"]); tries += 1
        res["one at a time, tests fed back"].append(p == n); share["one at a time, tests fed back"].append(p / n); rounds.append(tries)
print(f"done in {time.perf_counter() - t0:.0f} s\n")
for way, ok in res.items(): print(f"{way:32} all tests pass: {sum(ok):2} of {len(ok)} ({sum(ok) / len(ok):.0%}); tests passed {sum(share[way]) / len(share[way]):.0%}")
fixed = sum(b and not a for a, b in zip(res["one at a time"], res["one at a time, tests fed back"]))
print(f"\nfeeding the failing test back fixed {fixed} more; tries used on average {sum(rounds) / len(rounds):.1f} (most 4)")
print(f"of {fixes} “fixed” versions, {same_again} were the same code sent back unchanged")
