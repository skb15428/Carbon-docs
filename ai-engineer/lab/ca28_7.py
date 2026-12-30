# Purpose: thieves aren't a law of nature. They try, see what's stopped, and change. Twelve weeks: thieves who learn from what works, against a model that stays as it is, one that's trained anew, and one that also looks at what they can hardly change.
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as Trees
F_ = ["amount against usual", "payments 1 h", "new device", "other city", "unusual hour", "new shop", "cards on this device", "receiver seen with fraud", "receiver is new"]
def honest(n, r): return np.c_[r.normal(0, .75, n), r.poisson(.15, n), r.random(n) < .04, r.random(n) < .04, np.abs(r.normal(0, 3, n)), r.random(n) < .2, np.ones(n) + r.poisson(.05, n), r.random(n) < .002, r.random(n) < .03]
def thief(S, r, watch):          # S: his ways (n × 6): how much, how quickly, own phone, home city, at the usual hour, spread over many devices
    n = len(S); return np.c_[r.normal(S[:, 0], .4), r.poisson(S[:, 1]), r.random(n) < S[:, 2], r.random(n) < S[:, 3], np.abs(r.normal(0, S[:, 4])), r.random(n) < .9, 1 + r.poisson(S[:, 5]), r.random(n) < .55, r.random(n) < .5]
def war(retrain, hard, weeks=12, seed=0, n=400, tell=True):
    r = np.random.default_rng(seed); new = lambda k: np.c_[r.normal(1.5, .4, k), r.gamma(3, 1.2, k), r.uniform(.6, 1, k), r.uniform(.4, .9, k), r.uniform(4, 9, k), r.gamma(2, 1.5, k)]; S = new(n); use = list(range(9 if hard else 6)); H, B = honest(40_000, r), thief(S, r, 0); m = None; out = []
    for w in range(weeks):
        if m is None or (retrain and w % retrain == 0): Xb = B if len(B) < 1600 else B[-1600:]; m = Trees(max_iter=80, learning_rate=.1, max_leaf_nodes=15, random_state=0).fit(np.r_[H, Xb][:, use], np.r_[np.zeros(len(H)), np.ones(len(Xb))], sample_weight=np.r_[np.ones(len(H)), np.full(len(Xb), 1.)]); lim = np.quantile(m.predict_proba(honest(40_000, r)[:, use])[:, 1], .998)
        T = thief(S, r, 0); stop = m.predict_proba(T[:, use])[:, 1] > lim; loot = np.exp(T[:, 0]) * ~stop; out.append((stop.mean(), loot.mean())); B = np.r_[B, T]; win = np.argsort(-(loot + (0 if tell else .8 * r.random(n))))[:n // 5]; S = np.r_[S[win], S[r.choice(win, n - 2 * (n // 5))] * np.exp(r.normal(0, .25, (n - 2 * (n // 5), 6))), new(n // 5)]; S[:, 2:4] = S[:, 2:4].clip(0, 1); S[:, 0] = np.where(S[:, 0] < .02, r.normal(0, .3, n), S[:, 0]).clip(-1, 2.5)          # whoever earned something is copied and changed a little; more than 12 times the usual amount the card's limit doesn't allow
    return np.array(out)
if __name__ == "__main__":
    print("share of the thieves' payments stopped (2 honest ones in 1,000 stopped)\ndefence                                      | week 1 | 2 | 4 | 8 | 12 | loot per attempt in week 12 (his usual amount = 1)")
    for n, a, b in (("model stays as it is", 0, False), ("trained anew every 4 weeks", 4, False), ("trained anew every week", 1, False), ("stays, + who gets the money", 0, True), ("every week, + who gets the money", 1, True)): o = np.mean([war(a, b, seed=s) for s in range(5)], 0); print(f"{n:45}| " + " | ".join(f"{o[w, 0]:.0%}" for w in (0, 1, 3, 7, 11)) + f" | {o[11, 1]:.2f}")
