# Purpose: people who sit and wait. Little's law: people at the same time = arrivals per second × length of stay. First checked in the simulation. Then: a queue without a limit against one that says “sorry, full” early. Who's better off when too many come?
import numpy as np
from gpusim import report, run, work
def crowd(R, a=60, b=200): T = np.arange(a, b, .5); return np.mean([sum(r.t <= t < (r.end or 1e9) for r in R) for t in T])
if __name__ == "__main__":
    print("arrivals × stay = people at the same time (Little)\nper second | stay (average) | calculated | counted")
    for rate in (1, 2, 3, 4): R = run(work(rate, 200, 2), until=400); D = [r for r in R if 60 <= r.t < 190]; w = np.mean([r.end - r.t for r in D]); lam = len(D) / 130; print(f"{rate:10} | {w:12.1f} s | {lam * w:10.0f} | {crowd(R, 60, 190):.0f}")
    print("\n7 people per second, twice as many as the server manages. Limit: at most so many people in the house, everybody else is told at once\nlimit    | turned away | first token, slowest 5% | tokens/s | in time, of all who came")
    for lim in (None, 100, 45, 30):
        R = work(7, 200, 3); inside, keep, load = [], [], []          # rough gatekeeper: who's still inside is estimated with the length of the answer
        for r in R:
            inside = [e for e in inside if e > r.t]
            if lim is None or len(inside) < lim: keep.append(r); inside.append(r.t + .3 + r.out * (.02 + .0004 * min(len(inside), 100)))
        q = report(run(keep, until=300), 200); print(f"{lim or 'none':8} | {1 - len(keep) / len(R):11.0%} | {q['ttft95']:21.2f} s | {q['tps']:8.0f} | {q['ok'] * q['n'] / len(R):.0%}")
