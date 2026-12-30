# Purpose: 200,000 vectors on 16 machines. Spread by lot every question has to go to all of them. Or lay similar ones together and only ask the three nearest? And: how many hits does each machine have to send back so that the ten best are among them?
import numpy as np
from vecs import exact, hits, world
def kmeans(X, k, steps=12, seed=0):
    r = np.random.default_rng(seed); C = X[r.choice(len(X), k, replace=False)].copy()
    for _ in range(steps):
        a = (X @ C.T).argmax(1); C = np.stack([X[a == j].mean(0) if (a == j).any() else X[r.integers(len(X))] for j in range(k)]); C /= np.linalg.norm(C, axis=1, keepdims=True)
    return C.astype("float32")
if __name__ == "__main__":
    X, Q, *_ = world(); right = exact(X, Q); r = np.random.default_rng(1); lot = r.integers(0, 16, len(X)); C = kmeans(X[::4], 256); room = np.concatenate([(X[i:i + 20_000] @ C.T).argmax(1) for i in range(0, len(X), 20_000)]); size = np.bincount(room, minlength=256); load = np.zeros(16); house = np.zeros(256, int)          # 256 small rooms, shared out so that all the machines are equally full
    for j in np.argsort(-size): m = int(load.argmin()); house[j] = m; load[m] += size[j]
    near = house[room]; S = Q @ X.T; best = lambda i, where, k: [int(j) for j in where[np.argpartition(-S[i, where], min(k, len(where) - 1))[:k]]]
    print("16 machines, the ten best\n\nspread         | machines asked | hits | largest machine | busiest machine gets"); 
    def by_rooms(n):          # the machines in which the nearest rooms lie
        out, ask = [], np.zeros(16)
        for i, q in enumerate(Q):
            o = np.argsort(-(C @ q)); M = list(dict.fromkeys(house[o]))[:n]; ask[M] += 1; w = np.flatnonzero(np.isin(near, M)); out.append(best(i, w, 10))
        return hits(out, right), ask.max() / len(Q)
    print(f"by lot         | {16:14} | {1:4.0%} | {np.bincount(lot).max() / len(X):15.1%} | {1:.0%} of the questions"); [print(f"similar ones   | {n:14} | {h:4.0%} | {np.bincount(near).max() / len(X):15.1%} | {b:.0%}") for n in (1, 3, 6) for h, b in [by_rooms(n)]]
    parts = [np.flatnonzero(lot == m) for m in range(16)]; print("\nby lot: each machine sends back only its best …"); [print(f"   {k:2} → {16 * k:3} over the line, {hits([sorted((j for w in parts for j in best(i, w, k)), key=lambda j: -S[i, j])[:10] for i in range(len(Q))], right):.1%} of the ten best") for k in (1, 2, 3, 5, 10)]
    r = np.random.default_rng(2); t = lambda n: np.quantile(np.max(np.where(r.random((40_000, n)) < .01, 120, 8) * r.lognormal(0, .25, (40_000, n)), 1), [.5, .99]); print("\nthe slowest one counts (each machine 8 ms, one time in a hundred 120):"); [print(f"   {n:2} asked: middle {a:3.0f} ms, 99% under {b:3.0f} ms") for n in (1, 3, 16) for a, b in [t(n)]]
