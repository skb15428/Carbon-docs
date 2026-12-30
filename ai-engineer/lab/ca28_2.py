# Purpose: “the fourth payment in ten minutes” only helps if the counter knows about the third. How much fraud is caught if the counters are from last night, from an hour ago, from a minute ago, from now? And what does a stream do with an event that comes too late or twice?
import numpy as np
from pay import load, caught, world
from sklearn.ensemble import HistGradientBoostingClassifier as Trees
def quality(late):
    X, F = load(late=late); y = X[:, 6] > 0; tr = X[:, 0] < 40 * 86400; te = ~tr; m = Trees(max_iter=150, learning_rate=.08, class_weight={0: 1, 1: 20}, random_state=0).fit(F[tr], y[tr]); s = m.predict_proba(F[te])[:, 1]; k = X[te, 6]; lim = np.quantile(s[k == 0], .999); return [caught(y[te], s)] + [(s[k == j] > lim).mean() for j in (1, 2, 3)]
def windows(seed=0, minutes=600):          # payments per minute at one shop; 6% of the reports arrive late (by up to 5 minutes), 2% twice
    r = np.random.default_rng(seed); n = r.poisson(40, minutes); t = np.concatenate([np.sort(m + r.random(k)) for m, k in enumerate(n)]); a = t + r.exponential(.03, len(t)) + (r.random(len(t)) < .06) * r.uniform(0, 5, len(t)); i = np.arange(len(t)); d = r.random(len(t)) < .02; t, a, i = np.r_[t, t[d]], np.r_[a, a[d] + .2], np.r_[i, i[d]]; o = np.argsort(a); true = n
    def count(by, wait, dedupe):          # when is the minute closed, and whose clock counts?
        out = np.zeros(minutes); seen = set()
        for T, A, I in zip(t[o], a[o], i[o]):
            if dedupe and I in seen: continue
            seen.add(I); m = int(A if by == "arrival" else T)
            if m < minutes and (by == "arrival" or A < m + 1 + wait): out[m] += 1
        return np.abs(out - true).mean() / true.mean(), (out < true).sum() / minutes
    return [count("arrival", 0, False), count("event", 0, True), count("event", 1, True), count("event", 5, True)]
if __name__ == "__main__":
    print("counters are …      | fraud caught | stolen card | test payments | patient takeover   (1 in 1,000 honest ones stopped)")
    for n, s in (("from last night", 86400), ("an hour old", 3600), ("ten minutes old", 600), ("a minute old", 60), ("up to the second", 0)): a, b, c, d = quality(s); print(f"{n:20}| {a:12.0%} | {b:11.0%} | {c:13.0%} | {d:.0%}")
    print("\npayments per minute, counted in a stream                     | mistake | minutes counted too low"); [print(f"{n:61}| {a:6.1%} | {b:.0%}") for n, (a, b) in zip(("by the time of arrival, twice counts twice", "by the time of the payment, minute closed at once", "  … closed after 1 minute, duplicates thrown out", "  … closed after 5 minutes"), windows())]
    print("\nfor the decision nobody waits: it uses the open window. For the training and the report the closed one counts")
