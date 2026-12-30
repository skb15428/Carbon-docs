# Purpose: a hundred products are found. In what order? Weights by hand, a model that learns single marks, and one that learns ORDERS. And what does it learn from: people's marks for “fits”, or purchases?
import numpy as np, lightgbm as lgb, re
from lab import embed
from bazaar import Shop, BM25, ndcg, fuse, KIND, COLOUR, words
S = Shop(); T = [p["text"] for p in S.P]; B = BM25(T); V = embed(T, "e5"); MED = {k: np.median([p["price"] for p in S.P if p["kind"] == k]) for k in KIND}; TW = [set(words(p["title"])) for p in S.P]; rel = np.array([np.log(p["price"] / MED[p["kind"]]) for p in S.P]); sold = np.log1p([p["sold"] for p in S.P]); stars = np.array([p["rating"] for p in S.P]); GROUP = [({"women", "ladies"}, "w"), ({"men", "gents"}, "m"), ({"girls"}, "g"), ({"boys"}, "b")]
NAMES = ["keywords", "vectors", "share of words", "other colour", "other person", "price to usual", "stars", "sold", "title length"]
def candidates(q, e, k=100): b, v = B(q), V @ e; s = fuse(b, v) if b.any() else v; return np.argsort(-s, kind="stable")[:k], b, v
def feats(q, I, b, v): w = set(words(q)); c = w & set(COLOUR); g = {n for G, n in GROUP if w & G}; return np.array([[b[i], v[i], len(w & TW[i]) / max(1, len(w)), bool(c) and bool(TW[i] & set(COLOUR)) and not c & TW[i], bool(g) and bool({n for G, n in GROUP if TW[i] & G}) and not g & {n for G, n in GROUP if TW[i] & G}, rel[i], stars[i], sold[i], len(TW[i])] for i in I], np.float32)
def buys(f, I): return np.array([.0003, .004, .02, .07])[f[I]] * np.exp(.55 * S.good[I] - .7 * rel[I])          # how likely would somebody who looks at it buy it?
SEE = 1 / np.arange(1, 101) ** .8          # place 1 is seen by all, place 10 by 16%
def data(n, seed):
    Q = S.queries(n, None, seed); E = embed([q for q, *_ in Q], "e5", "query"); out = []
    for (q, J, st), e in zip(Q, E): I, b, v = candidates(q, e); f = S.fits(J); out.append((q, st, I, feats(q, I, b, v), f, buys(f, I)))
    return out
hand = lambda X: X[:, 0] / 10 + 4 * X[:, 1] + 2 * X[:, 2] - 3 * X[:, 3] - 3 * X[:, 4] + .15 * X[:, 7]
def fit(kind, D, y, w=None): p = dict(n_estimators=250, learning_rate=.05, num_leaves=15, min_child_samples=30, verbose=-1, random_state=0); X = np.concatenate([d[3] for d in D]); y = np.concatenate(y); g = [len(d[2]) for d in D]; return (lgb.LGBMRanker(label_gain=list(2. ** np.arange(16) - 1), **p).fit(X, y, group=g, sample_weight=w) if kind == "order" else lgb.LGBMRegressor(**p).fit(X, y)).predict
def exam(score, D): R = [(lambda o: (ndcg(I[o], f), (P[o][:10] * SEE[:10]).sum() * 100))(np.argsort(-score(X), kind="stable")) for q, st, I, X, f, P in D]; return np.mean(R, 0)
if __name__ == "__main__":
    A, Z = data(1500, 11), data(500, 12); r = np.random.default_rng(0); rows = {"as found (keywords + vectors)": lambda X: -np.arange(len(X)), "weights by hand": hand}; mark = [d[4][d[2]] for d in A]; rows["single marks (pointwise)"] = fit("mark", A, mark); rows["orders (LambdaMART), marks 0–3"] = fit("order", A, mark)
    few = r.choice(1500, 150, replace=False); rows["  … with a tenth of the marks"] = fit("order", [A[i] for i in few], [mark[i] for i in few]); sale = [r.poisson(d[5] * 60) for d in A]; rows["orders, from purchases only"] = fit("order", A, [np.minimum(s * 3, 15) for s in sale]); rows["orders, marks + purchases"] = fit("order", A, [np.minimum(m * 2 + 2 * s, 15) for m, s in zip(mark, sale)])
    print("500 new searches                         | does it fit? (nDCG) | purchases per 100 searches"); [print(f"{n:41}| {a:19.3f} | {b:.2f}") for n, f in rows.items() for a, b in [exam(f, Z)]]; best = np.mean([(np.sort(d[5])[::-1][:10] * SEE[:10]).sum() * 100 for d in Z]); print(f"{'(who knew everything)':41}| {'':19} | {best:.2f}")
    m = rows["orders, marks + purchases"].__self__; g = m.booster_.feature_importance("gain"); print("\nwhat does it look at?", ", ".join(f"{n} {x:.0%}" for x, n in sorted(zip(g / g.sum(), NAMES), reverse=True)[:6]))
