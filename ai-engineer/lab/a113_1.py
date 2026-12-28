# Purpose: who's quicker, engine A or engine B? Depends on who's asking. The same two (simulated) engines in five tests: four popular ones that go wrong, and one with real traffic. A calculates a bit quicker, B keeps known beginnings in a cache by default.
import numpy as np
from gpusim import GPU, Req, report, run, work
A, B = GPU(fixed=.002), GPU(fixed=.0035, flop=1.98e15 * .93)
def test(g, R, cache, **k):
    if cache: seen = set(); [(setattr(r, "cached", min(r.inp - 1, r.tag[1])) or setattr(r, "left", r.inp - r.cached)) if r.tag and r.tag[0] in seen else seen.add(r.tag[0] if r.tag else None) for r in sorted(R, key=lambda r: r.t)]
    return report(run(R, g, chunk=2048, until=400, **k))
def real(rate=3.3, seed=0):          # six assistants, each with its own fixed beginning, real lengths, random arrivals
    r = np.random.default_rng(seed); R = work(rate, 150, seed)
    for x in R: k = int(r.integers(6)); x.tag = (k, int(min(x.inp * .75, 900)))
    return R
TESTS = {"the same question 500 times": (lambda: [Req(i * .15, 1000, 200, tag=("q", 999)) for i in range(500)], {}, "ttft95"), "one after the other, one user": (lambda: [Req(i * 8., 1000, 200) for i in range(30)], {}, "tpot"), "everything at once, answers all 128 long": (lambda: [Req(0, 128, 128) for _ in range(1000)], {}, "tps"), "the defaults: A 256 people, B 32": (lambda: work(3.3, 150, 0), "limit", "good"), "real lengths, arrivals, beginnings": (real, {}, "good")}
if __name__ == "__main__":
    print(f"{'test':42} | measured                   | A      | B      | winner")
    for n, (f, k, m) in TESTS.items():
        a = test(A, f(), False, batch=256); b = test(B, f(), True, batch=32 if k == "limit" else 256); low = m in ("ttft95", "tpot"); s = 1000 if low else 1; w = "A" if (a[m] < b[m]) == low else "B"; print(f"{n:42} | {dict(ttft95='first token, slowest 5% (ms)', tpot='per token (ms)', tps='tokens/s altogether', good='tokens/s in time')[m]:26} | {a[m] * s:6.0f} | {b[m] * s:6.0f} | {w}")
    a, b = test(A, real(), True), test(B, real(), True); print(f"\nand if A's cache is switched on as well (it only wasn't the default): A {a['good']:.0f}, B {b['good']:.0f} tokens/s in time")
