# Purpose: you can have 150 of 1,500 messages labelled. Which ones? At random, the ones the model's most unsure about, or a mixture that also covers everything? A real classifier on embeddings, a rare kind included, ten rounds.
import numpy as np
from sklearn.linear_model import LogisticRegression
from lab import embed
from tune import FORM, FORM2, KIND, WISH, NAMES, CITY, ITEM
def pool(n=1500, seed=0): r = np.random.default_rng(seed); K = r.choice(list(KIND), n, p=[.50, .30, .17, .03]); P = lambda a: a[int(r.integers(len(a)))]; return [P(FORM + FORM2).format(n=P(NAMES), c=P(CITY), i=P(ITEM), o=r.integers(1000, 9999), k=P(KIND[k]), w=P(WISH[P(list(WISH))])) for k in K], K
def fit(E, K, idx): return LogisticRegression(C=20, max_iter=3000, class_weight="balanced").fit(E[idx], K[idx]) if len(set(K[idx])) > 1 else None
def choose(how, E, K, have, n, r):
    rest = np.setdiff1d(np.arange(len(K)), have); m = fit(E, K, have)
    if how == "at random" or m is None: return r.choice(rest, n, replace=False)
    p = np.sort(m.predict_proba(E[rest]), 1); unsure = -(p[:, -1] - p[:, -2]); top = rest[np.argsort(-unsure)]
    if how == "unsure ones": return top[:n]
    out = []; [out.append(i) for i in top if len(out) < int(n * .8) and (not out or (E[out] @ E[i]).max() < .97)]; left = np.setdiff1d(rest, out); return np.concatenate([out, r.choice(left, n - len(out), replace=False)]).astype(int)          # unsure, but not ten times the same, and a fifth at random
if __name__ == "__main__":
    M, K = pool(); E = embed(M); MT, KT = pool(600, 9); ET = embed(MT); hows = ("at random", "unsure ones", "mixture"); R = {h: {} for h in hows}; rare = {h: [] for h in hows}
    for h in hows:
        for s in range(10):
            r = np.random.default_rng(s); have = r.choice(len(K), 30, replace=False)
            while True:
                m = fit(E, K, have); y = m.predict(ET); R[h].setdefault(len(have), []).append(np.mean([(y[KT == k] == k).mean() for k in KIND]))
                if len(have) >= 150: break
                have = np.concatenate([have, choose(h, E, K, have, 30, r)])
            rare[h].append((K[have] == "missing").sum())
    print("labels:            " + " | ".join(f"{n:4}" for n in R["at random"]) + " | rare kind among the 150"); [print(f"{h:18} " + " | ".join(f"{np.mean(v):4.0%}" for v in R[h].values()) + f" | {np.mean(rare[h]):.1f}") for h in hows]; print("(right on average over the four kinds, 10 rounds)")
