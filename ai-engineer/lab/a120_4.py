# Purpose: decide BEFORE answering, from the question alone: brief or long? A router learns it from examples of what went well and what didn't: search vectors + a straight line. Against a rule by hand (count the numbers). Always tested with questions it hasn't seen.
import re
import numpy as np
from lab import embed
from tasks import cheap, dear, make
def fit(X, y, steps, lr, reg):
    w, b = np.zeros(X.shape[1]), 0.
    for _ in range(steps): p = 1 / (1 + np.exp(-(X @ w + b))); w -= lr * (X.T @ (p - y) / len(y) + reg * w); b -= lr * float((p - y).mean())
    return lambda Z: 1 / (1 + np.exp(-(Z @ w + b)))
def crossed(V, y, folds=5, seed=0): i = np.random.default_rng(seed).permutation(len(y)); out = np.zeros(len(y)); [out.__setitem__(i[k::folds], fit(V[np.setdiff1d(i, i[k::folds])], y[np.setdiff1d(i, i[k::folds])], 400, .5, 1e-2)(V[i[k::folds]])) for k in range(folds)]; return out          # each question's judged by a router that hasn't seen it
def play(p, C, D, share):          # the `share` with the best chances gets the brief answer
    o = np.argsort(-p); k = round(share * len(p)); I = set(o[:k]); return sum((C if i in I else D)[i]["ok"] for i in range(len(p))) / len(p), sum((C if i in I else D)[i]["n"] for i in range(len(p))) / len(p)
if __name__ == "__main__":
    X = make(); C, D = [cheap(x) for x in X], [dear(x) for x in X]; y = np.array([c["ok"] for c in C], float); V = embed([x["q"] for x in X], model="e5", kind="query"); V = (V - V.mean(0)) / V.std(0) / 8; numbers = np.array([len(re.findall(r"\d+", x["q"])) for x in X]); P = {"by lot": np.random.default_rng(0).random(120), "count the numbers": -numbers.astype(float) + np.random.default_rng(1).random(120) / 100, "learnt (vectors + line)": crossed(V, y), "clairvoyant": y + np.random.default_rng(2).random(120) / 100}
    from a120_3 import auc
    print("router                  | separates | 50% brief: right, tokens | 65% brief: right, tokens | 80% brief: right, tokens"); [print(f"{n:24}| {auc(p, y > 0):9.2f} | " + " | ".join(f"{a:16.0%}, {b:6.0f}" for s in (.5, .65, .8) for a, b in [play(p, C, D, s)])) for n, p in P.items()]
    print(f"\nall long: {np.mean([d['ok'] for d in D]):.0%}, {np.mean([d['n'] for d in D]):.0f} tokens | deciding takes one search vector, 5 to 15 ms")
