# Purpose: giving good context: the small model, standing in for an AI coding tool, writes five small shop functions from three kinds of prompt: one vague sentence, a signature with a docstring and examples, and that plus the tests it must pass. Each reply is run against hidden tests; six tries per task and prompt.
import time
from codegen import TASKS, extract, generate, run_tests
LEVELS = {
    "one sentence": lambda t: t["vague"],
    "signature, docstring, examples": lambda t: "Write this function. Keep the name and signature. Return only the code.\n\n" + t["spec"],
    "… plus the tests it must pass": lambda t: "Write this function so that every test below passes. Keep the name and signature. Return only the code.\n\n" + t["spec"]
                                         + "\n\n# tests\n" + "\n".join(f"assert {e} == {w!r}" for e, w in t["tests"]),
}
res, t0 = {}, time.perf_counter()
for level, make in LEVELS.items():
    for name, t in TASKS.items():
        for seed in range(6):
            p, n, why = run_tests(extract(generate(make(t), seed=seed)), t["tests"])
            res.setdefault(level, []).append((name, p, n, why))
print(f"{len(res) * len(TASKS) * 6} generations in {time.perf_counter() - t0:.0f} s\n")
print(f"{'prompt':32} {'tests passed':>13} {'all tests pass':>15}   by task (all pass, of 6)")
for level, rows in res.items():
    tp, tn = sum(r[1] for r in rows), sum(r[2] for r in rows); full = sum(r[1] == r[2] for r in rows)
    by = {n: sum(r[1] == r[2] for r in rows if r[0] == n) for n in TASKS}
    print(f"{level:32} {tp / tn:12.0%} {full:9} of {len(rows)}   " + ", ".join(f"{n} {v}" for n, v in by.items()))
vague_fail = [r[3] for r in res["one sentence"] if r[1] == 0]
print(f"\nwhy vague prompts failed: {sum('NameError' in w for w in vague_fail)} of {len(vague_fail)} renamed the function, e.g. “{next(w for w in vague_fail if 'NameError' in w)}”")
