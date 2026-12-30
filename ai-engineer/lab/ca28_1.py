# Purpose: the shop's waiting, the card's in the machine: 100 ms for yes or no. Six questions to stores, one model, a few rules. What happens to the slowest hundredth, and what does the decision look like if one store doesn't answer in time?
import numpy as np
from pay import load, caught
from sklearn.ensemble import HistGradientBoostingClassifier as Trees
r = np.random.default_rng(0); ASK = {"card: last 24 h": 6, "card: habits": 5, "device": 6, "shop": 5, "city, distance": 3, "graph: who knows whom": 14}          # middle, in ms
def times(n=200_000, hiccup=.004): return {k: np.where(r.random(n) < hiccup, r.uniform(60, 400, n), v * np.exp(r.normal(0, .35, n))) for k, v in ASK.items()}
if __name__ == "__main__":
    T = np.array(list(times().values())); base = 12 + 6 * np.exp(r.normal(0, .3, T.shape[1])); q = lambda x: f"{np.median(x):5.0f} | {np.quantile(x, .99):4.0f} | {np.quantile(x, .999):5.0f} | {(x > 100).mean():.2%}"          # base: network, model, rules, log
    print("way                                      | middle | 99% | 99.9% | over 100 ms"); print(f"{'one question after the other':41}| {q(base + T.sum(0))}\n{'all at once, wait for all':41}| {q(base + T.max(0))}\n{'all at once, go on after 40 ms':41}| {q(base + np.minimum(T.max(0), 40))}"); miss = (T > 40).any(0).mean(); print(f"in {miss:.1%} of the decisions one answer's missing. So the decision has to be possible without it:\n")
    X, F = load(); y = X[:, 6] > 0; tr = X[:, 0] < 40 * 86400; te = ~tr; g = {"everything there": [], "without the card's last 24 h": [2, 3, 4, 5, 13], "without the device": [7, 10], "without city and distance": [8, 9]}
    m = Trees(max_iter=150, learning_rate=.08, class_weight={0: 1, 1: 20}, random_state=0).fit(F[tr], y[tr]); G = F.copy(); hide = r.random(F.shape) < .12; G[hide] = np.nan; m2 = Trees(max_iter=150, learning_rate=.08, class_weight={0: 1, 1: 20}, random_state=0).fit(np.r_[F[tr], G[tr]], np.r_[y[tr], y[tr]])          # m2 has practised with holes
    print("missing                       | fraud caught, 1 in 1,000 honest ones stopped: 0 put in instead | model has practised with holes")
    for n, c in g.items(): A, B = F[te].copy(), F[te].copy(); A[:, c] = 0; B[:, c] = np.nan; print(f"{n:30}| {caught(y[te], m.predict_proba(A)[:, 1]):66.0%} | {caught(y[te], m2.predict_proba(B)[:, 1]):.0%}")
    print(f"\n{len(X):,} payments, {y.sum()} of them fraud = {y.mean():.2%}")
