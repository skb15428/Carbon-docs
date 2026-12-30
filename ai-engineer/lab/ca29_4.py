# Purpose: new ads every hour, moods that change. How much does a model lose if it's an hour, a day, a week old? And what does learning on the fly do with an hour in which the click counter was broken?
import numpy as np
from ads import Net, FTRL, buckets, ne
import copy
N = Net(seed=2); X = N.names(N.u, N.a, N.g, N.t); I = buckets(X, 22)
def play(every, y=None, guard=False, step=512):          # every … days the serving copy gets the newest state
    m, live, out, next_, y = FTRL(22), None, np.zeros(N.n), 0., N.y if y is None else y; seen = []; stopped = 0
    for a in range(0, N.n, step):
        j = np.arange(a, min(N.n, a + step)); t = N.t[a]
        if live is None or t >= next_: 
            live = (m.z.copy(), m.n.copy()) if every else None; next_ = t + (every or 0)
        if every: z, n = m.z, m.n; m.z, m.n = live; out[j] = m.guess(I[j]); m.z, m.n = z, n
        else: out[j] = m.guess(I[j])
        seen = (seen + [(y[j].sum(), m.guess(I[j]).sum())])[-8:]; c, e = np.sum(seen, 0)
        if guard and t > 2 and (not .4 < c / e < 2.5 or y[j].sum() == 0): stopped += 1; continue          # far too many or too few clicks in the last 4,000 impressions: don't learn from it, ring
        m.learn(I[j], y[j])
    return out, stopped
if __name__ == "__main__":
    te = N.t >= 7; young = te & (N.t - N.born[N.a] < 1); print("the serving model is renewed … | mistake | with ads younger than a day"); b = None
    for n, e in (("never after day 7", 99), ("once a week", 7.), ("every day", 1.), ("every hour", 1 / 24), ("all the time", 0)):
        if e == 99: m = FTRL(22); [m.learn(I[a:a + 512], N.y[a:a + 512]) for a in range(0, (N.t < 7).sum() - 512, 512)]; o = np.concatenate([m.guess(I[a:a + 65536]) for a in range(0, N.n, 65536)])
        else: o, _ = play(e)
        print(f"{n:31}| {ne(N.y[te], o[te]):.4f} | {ne(N.y[young], o[young]):.4f}")
    y = N.y.copy(); hole = (N.t >= 9) & (N.t < 9.25); y[hole] = 0; print(f"\non day 9 the click counter's broken for six hours: {hole.sum():,} impressions, 0 clicks\n                              | guessed / real in the 6 hours afterwards | mistake"); w = (N.t >= 9.25) & (N.t < 9.5)
    for n, z, g in (("counter works", None, False), ("learns from it", y, False), ("  with a guard", y, True)): o, s = play(0, z, g); print(f"{n:30}| {o[w].mean() / N.y[w].mean():40.2f} | {ne(N.y[w], o[w]):.4f}" + (f"   ({s} batches left out)" if g else ""))
