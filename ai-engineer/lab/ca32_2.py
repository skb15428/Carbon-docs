# Purpose: 40,000 clips have come home, people can label 600 a week. Which ones? By lot, where the network's unsure, as different as possible, or what looks like yesterday's mistakes? Really trained: a small network on drawn camera pictures, nearly all of them cars.
import numpy as np
from road import *
def spread(V, k, start):          # always the one that's furthest away from everything chosen so far
    d = np.full(len(V), 9.) if not len(start) else 1 - (V @ start.T).max(1); out = []
    for _ in range(k): i = int(d.argmax()); out.append(i); d = np.minimum(d, 1 - V @ V[i]); d[i] = -1
    return out
def pick(way, m, X, k, r, have, fails):
    p, V = look(m, X); s = np.sort(p, 1); doubt = 1 - (s[:, -1] - s[:, -2])
    if way == "by lot": return r.choice(len(X), k, replace=False)
    if way == "where it's unsure": return np.argsort(-doubt)[:k]
    if way == "as different as possible": return spread(V, k, look(m, have)[1])
    if way == "unsure, and different": c = np.argsort(-doubt)[:k * 8]; return c[spread(V[c], k, np.zeros((0, V.shape[1])))]
    f = look(m, fails)[1] if len(fails) else V[:1]; near = (V @ f.T).max(1); c = np.argsort(-doubt)[:k * 8]; a = np.argsort(-near)[:k // 2]; b = [i for i in c[spread(V[c], k, np.zeros((0, V.shape[1])))] if i not in set(a)][:k - len(a)]; return np.r_[a, b]          # half: looks like something it got wrong lately
if __name__ == "__main__":
    X0, y0, _ = heap(1500, 1); XT, yT, _ = heap(2400, 9, np.full(8, 1 / 8)); XF, yF, _ = heap(30_000, 5); print("in 1,500 labelled ones:", dict(zip(CLASS, np.bincount(y0, minlength=8).tolist()))); rows = {}
    for way in ("by lot", "where it's unsure", "as different as possible", "unsure, and different", "unsure + like the mistakes"):
        R, got = [], np.zeros(8)
        for seed in range(2):
            r = np.random.default_rng(seed); P, yp, _ = heap(40_000, 100 + seed); X, y = X0, y0; m = teach(X, y, seed=seed); A = []
            for week in range(3): q, _ = look(m, XF); w = q.argmax(1) != yF; k = pick(way, m, P, 600, r, X, XF[w & (yF >= 5)][:200] if way.endswith("mistakes") else XF[:0]); X, y = np.concatenate([X, P[k]]), np.r_[y, yp[k]]; got += np.bincount(yp[k], minlength=8) / 2; m = teach(X, y, 700, seed=seed); a = look(m, XT)[0].argmax(1); A.append([(a[yT == j] == j).mean() for j in range(8)])
            R.append(A)
        R = np.mean(R, 0); rows[way] = R; print(f"{way:28}| found in 1,800 labelled: cones {got[5]:3.0f}, cows {got[6]:3.0f}, tyres {got[7]:3.0f} | recognised after 3 weeks: common kinds {R[2][:3].mean():.0%}, people + cyclists {R[2][3:5].mean():.0%}, rare kinds {R[2][5:].mean():.0%}")
