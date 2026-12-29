# Purpose: a wheel can also turn backwards. Two loops, both calculated: a recommendation that only learns from what it has shown itself, and a classifier that's trained on its own answers. What's left after ten rounds?
import numpy as np
from sklearn.linear_model import LogisticRegression
def shelf(rounds=10, explore=0., seed=0):          # 20 products, equally good; shown are the 5 with the most clicks so far
    r = np.random.default_rng(seed); q = np.full(20, .10); clicks = r.poisson(5, 20).astype(float); shown = np.zeros(20)
    for _ in range(rounds): top = np.argsort(-clicks)[:5]; n = np.full(20, explore * 1000 / 20); n[top] += (1 - explore) * 200; clicks += r.binomial(n.astype(int), q); shown += n
    return (shown > 0).sum(), np.sort(clicks)[::-1][:5].sum() / clicks.sum()
def own_food(rounds=8, fresh=0, seed=0):          # learns from its own labels
    r = np.random.default_rng(seed); X = r.normal(size=(600, 8)); w = r.normal(size=8); y = (X @ w > .9).astype(int); T = r.normal(size=(4000, 8)); yt = (T @ w > .9).astype(int); k = r.choice(600, 40, replace=False); m = LogisticRegression().fit(X[k], y[k]); out = [(m.predict(T)[yt == 1] == 1).mean()]
    for _ in range(rounds):
        X2 = r.normal(size=(600, 8)); lab = m.predict(X2); A, b = X2, lab
        if fresh: f = r.choice(600, fresh, replace=False); lab[f] = (X2[f] @ w > .9).astype(int); A, b = X2, lab; m = LogisticRegression().fit(A, b, sample_weight=np.where(np.isin(np.arange(600), f), 6., 1.))
        else: m = LogisticRegression().fit(A, b)
        out.append((m.predict(T)[yt == 1] == 1).mean())
    return out
if __name__ == "__main__":
    print("20 equally good products, 10 rounds        | ever shown again | share of clicks of the first five"); [print(f"{n:42} | {np.mean([shelf(explore=e, seed=s)[0] for s in range(20)]):10.0f} of 20    | {np.mean([shelf(explore=e, seed=s)[1] for s in range(20)]):.0%}") for n, e in (("only shows what's been clicked", 0.), ("10% are shown at random", .1), ("30%", .3))]
    print("\nfinds the rarer kind, round by round (mean of 20 tries)"); [print(f"{n:34} " + " ".join(f"{v:4.0%}" for v in np.mean([own_food(fresh=f, seed=s) for s in range(20)], 0))) for n, f in (("trained on its own answers", 0), ("+ 30 labels by people per round", 30))]
