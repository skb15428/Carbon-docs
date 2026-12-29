# Purpose: was it worth it? The best prompt against the fine-tuned model on exactly the same messages: not only two averages, but who won on which message, how certain that is, and in which group the new one is worse.
import json, numpy as np
from math import comb
from a127_1 import read, ways
from tune import NEW, TEST
KEYS = ["name", "city", "item", "order", "kind", "wish"]
def marks(A, T):          # share of the fields right, per message
    out = []
    for w, (_, a) in zip(A, T):
        try: d = read(w)
        except ValueError: d = {}
        out.append([d.get(k) == json.loads(a)[k] for k in KEYS])
    return np.array(out)
def sign(a, b): w, l = int((b > a).sum()), int((b < a).sum()); n = w + l; return w, l, min(1., 2 * sum(comb(n, i) for i in range(max(w, l), n + 1)) / 2 ** n)          # how often would chance bring such a result?
def between(a, b, r, k=4000): d = b - a; m = [d[r.integers(0, len(d), len(d))].mean() for _ in range(k)]; return np.percentile(m, [2.5, 97.5])
if __name__ == "__main__":
    r = np.random.default_rng(0); M = {}
    for g, T in (("known ways of writing", TEST[:40]), ("new people and ways", NEW[:40])):
        W = ways(T); A, B = (marks(W[n](), T) for n in ("+ 3 similar ones looked up", "2 million, fine-tuned")); a, b = A.mean(1), B.mean(1); w, l, p = sign(a, b); lo, hi = between(a, b, r); M[g] = A, B
        print(f"{g}: fields right {a.mean():.0%} → {b.mean():.0%}, difference {b.mean() - a.mean():+.0%} (95%: {lo:+.0%} to {hi:+.0%}); better on {w}, worse on {l} messages, by chance: {p:.4f}")
    print("\nfield | " + " | ".join(f"{g}: prompt → tuned" for g in M)); [print(f"{k:5} | " + " | ".join(f"{A[:, i].mean():>27.0%} → {B[:, i].mean():.0%}" for A, B in M.values())) for i, k in enumerate(KEYS)]
