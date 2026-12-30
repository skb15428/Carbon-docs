# Purpose: nobody marks a million searches, but there are clicks. What's at the top is clicked on because it's at the top. A ranking learned from clicks learns the OLD ranking. How do you find out how much a place is worth, and calculate it out?
import numpy as np
import ca30_2 as L
SEE = 1 / np.arange(1, 101) ** 1.1; LIKE = np.array([.02, .06, .22, .5])          # is it looked at? does it please? (the program knows neither)
PULL = np.exp(.5 * L.S.good - .3 * L.rel)          # a good, not too expensive product pleases more
def old(X): return X[:, 0] / 10 + 1.2 * X[:, 7]          # up to now: keywords and best-sellers
def log(D, times=60, swap=0., seed=0):          # who's shown what, who clicks. swap: share of the pages on which place 1 changes places with a random one of the first 20
    r = np.random.default_rng(seed); out = []
    for q, st, I, X, f, P in D:
        base = np.argsort(-old(X), kind="stable"); C, N, W = np.zeros(len(I)), np.zeros(len(I)), np.zeros((len(I), 2))
        for _ in range(times):
            o = base.copy()
            if r.random() < swap: j = r.integers(1, 20); o[0], o[j] = o[j], o[0]
            c = r.random(len(o)) < SEE[:len(o)] * LIKE[f[I[o]]] * PULL[I[o]]; C[o] += c; N += 1; k = np.arange(len(o)); W[o, 0] += c / np.maximum(EST[k], .04)          # not more than 25 times: a chance click at place 90 mustn't count 200 times; W[o, 1] += 1
        out.append((C / times, W[:, 0] / times))
    return out
def places(D, seed=1, pages=60_000):          # how much is place k worth? the same product at place 1 and at place k: compare the clicks
    r = np.random.default_rng(seed); a, b, n = np.zeros(20), np.zeros(20), np.zeros(20)
    for _ in range(pages):
        q, st, I, X, f, P = D[r.integers(len(D))]; o = np.argsort(-old(X), kind="stable"); k = r.integers(1, 20); x, y = o[0], o[k]; like = np.minimum(LIKE[f[I]] * PULL[I], 1)          # half the pages: normal; half: swapped
        if r.random() < .5: a[k] += r.random() < SEE[0] * like[x]; b[k] += r.random() < SEE[k] * like[y]
        else: a[k] += r.random() < SEE[0] * like[y]; b[k] += r.random() < SEE[k] * like[x]
        n[k] += 1
    p = np.r_[1., (b[1:] + .5) / (a[1:] + .5)]; k = np.arange(1, 21); s = np.polyfit(np.log(k[1:]), np.log(np.minimum(p[1:], 1)), 1)[0]; return p, 1 / np.arange(1, 101) ** -s
if __name__ == "__main__":
    A, Z = L.data(1500, 11), L.data(500, 12); p, EST = places(A); print("worth of a place (1 = place 1), found out by swapping on 60,000 pages:\nplace          1     2     3     5    10    20\nfound out " + " ".join(f"{EST[k]:5.2f}" for k in (0, 1, 2, 4, 9, 19)) + "\ntrue      " + " ".join(f"{SEE[k]:5.2f}" for k in (0, 1, 2, 4, 9, 19)))
    raw = log(A); y = lambda c, s=1.: np.minimum(np.round(c / max(1e-9, s) * 15), 15).astype(int); top = lambda t: np.quantile(np.concatenate(t), .998); c, w = [a for a, _ in raw], [b for _, b in raw]; rows = {"the old ranking": old, "learned from clicks as they are": L.fit("order", A, [y(x, top(c)) for x in c]), "  each click ÷ worth of its place": L.fit("order", A, [y(x, top(w)) for x in w])}; sw = log(A, swap=.05, seed=3); w2 = [b for _, b in sw]; rows["  … and 5% of the pages with a swap"] = L.fit("order", A, [y(x, top(w2)) for x in w2]); rows["learned from people's marks"] = L.fit("order", A, [d[4][d[2]] for d in A])
    print("\n500 new searches                    | does it fit? (nDCG) | purchases per 100 searches | first ten the same as the old ones")
    for n, f in rows.items(): a, b = L.exam(f, Z); same = np.mean([len(set(np.argsort(-f(d[3]), kind="stable")[:10]) & set(np.argsort(-old(d[3]), kind="stable")[:10])) / 10 for d in Z]); print(f"{n:36}| {a:19.3f} | {b:26.2f} | {same:.0%}")
