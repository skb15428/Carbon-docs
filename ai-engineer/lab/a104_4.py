# Purpose: a load test that doesn't lie. Same average lengths, tested in three ways: every question equally long; lengths spread as in reality; and with a script that only asks again when the answer is there. What does each one promise?
import numpy as np
from gpusim import GPU, Req, report, run, work
def equal(rate, sec, seed): R = work(rate, sec, seed); a, b = int(np.mean([r.inp for r in R])), int(np.mean([r.out for r in R])); return [Req(r.t, a, b) for r in R]
if __name__ == "__main__":
    print("4.5 people per second, on average the same number of tokens\n" + f"{'':34} first token, slowest 5% | per token, slowest 5% | total, slowest 5%")
    for n, f in (("all questions equally long", equal), ("lengths spread as in reality", work)): q = [report(run(f(4.5, 240, s), until=400)) for s in range(3)]; m = lambda k: np.mean([x[k] for x in q]); print(f"{n:34} {m('ttft95'):21.2f} s | {m('tpot95') * 1000:18.0f} ms | {m('e2e95'):.1f} s")
    W = work(4.5, 240, 0); a, b = (np.array([getattr(r, k) for r in W]) for k in ("inp", "out")); print(f"\nlengths in reality: middle {np.median(a):.0f} and {np.median(b):.0f} tokens, average {a.mean():.0f} and {b.mean():.0f}, longest 1% over {np.quantile(a, .99):,.0f} and {np.quantile(b, .99):,.0f}")
    print("\nthe server stands still for 10 seconds. First token, 3 people per second for 2 minutes"); R = run(work(3, 120, 2)); f = np.array([r.first - r.t for r in R]); t = np.array([r.t for r in R]); hit = np.where((t > 50) & (t < 60), 60 - t, 0); real = f + hit; k = np.flatnonzero(hit); once = np.delete(real, k[1:])
    print(f"  asked at fixed times, whatever happens: {(real > 1).sum():3} of {len(real)} wait more than 1 s, slowest 5%: {np.quantile(real, .95):.1f} s\n  a script that asks one after the other: {(once > 1).sum():3} of {len(once)}, slowest 5%: {np.quantile(once, .95):.1f} s (it stands still as well, and so notices it only once)")
