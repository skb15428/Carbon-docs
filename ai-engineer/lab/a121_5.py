# Purpose: work while the person's still typing. When they pause for a moment, search already with what's there. How often is it still right at the end, how much time does it save, how much work is for nothing? Plus: what opening a new connection costs.
import numpy as np
def typing(r):          # words come one after the other, now and then a pause for thought; afterwards a moment until “send”
    n = int(r.integers(5, 14)); gaps = r.lognormal(np.log(.45), .5, n); gaps[r.random(n) < .12] += r.uniform(.6, 2.5); return np.cumsum(gaps), r.lognormal(np.log(.7), .6)
def play(pause, work=.76, n=20000, seed=0):          # pause: search as soon as nothing has been typed for so long; work: check + rewrite + search in seconds
    r = np.random.default_rng(seed); saved, runs, hit = [], 0, 0
    for _ in range(n):
        t, wait = typing(r); send = t[-1] + wait; gaps = np.diff(np.append(t, send)); st = [a + pause for a, g in zip(t, gaps) if g > pause]; runs += len(st); last = gaps[-1] > pause; hit += last; saved.append(min(work, max(0., send - st[-1])) if last else 0.)
    return hit / n, np.mean(saved), runs / n
if __name__ == "__main__":
    print("search already when nothing has been typed for …   | ready or under way at “send” | saved on average | searches per question")
    for p in (.3, .6, 1.): a, b, c = play(p); print(f"{p:.1f} s{'':47} | {a:28.0%} | {b * 1000:11.0f} ms | {c:.1f}")
    rtt = .08; print(f"\nnew connection to a provider {rtt * 1000:.0f} ms away: TCP {rtt * 1000:.0f} + encryption {rtt * 1000:.0f} + question {rtt * 1000:.0f} = {3 * rtt * 1000:.0f} ms before the model begins; with a connection that's kept open: {rtt * 1000:.0f} ms. With 5 calls per answer: {5 * 2 * rtt * 1000:.0f} ms saved")
