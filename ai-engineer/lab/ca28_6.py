# Purpose: 12 people look at suspicious payments, each manages 60 a day. The model has 4,000 it isn't sure about. Which ones do they get? By probability, by money, or by thief? And how do their answers come back into the model?
import numpy as np
from pay import load
from sklearn.ensemble import HistGradientBoostingClassifier as Trees
X, F = load(seed=11, thieves=(3., .5, 2.5)); y = X[:, 6] > 0; day = X[:, 0] / 86400; tr = day < 25; m = Trees(max_iter=150, learning_rate=.08, max_leaf_nodes=15, random_state=0).fit(F[tr], y[tr]); p = m.predict_proba(F)[:, 1]; A = X[:, 3]; card, dev = X[:, 1], X[:, 4]
def days(order, capacity, group=False, seed=0, wrong=.06):          # what's saved: the rest of what this thief would have taken, once somebody's looked at it (2 hours later)
    r = np.random.default_rng(seed); saved = seen = hits = 0.; blocked = {}
    for d in range(25, 60):
        I = np.where((day >= d) & (day < d + 1) & (p > .002) & (p < .9))[0]; I = I[[not (card[i] in blocked and blocked[card[i]] < X[i, 0]) for i in I]]; s = {"chance": r.random(len(I)), "probability": p[I], "money": p[I] * A[I], "money still at stake": p[I] * (A[I] + 4 * np.exp(F[I, 1] - F[I, 0]))}[order]; todo = I[np.argsort(-s)]; left = capacity; done = set()
        for i in todo:
            if left < 1: break
            if group and (card[i] in done or dev[i] in done): continue          # one thief, one case: all his payments lie on the same page
            left -= 1; seen += 1; done |= {card[i], dev[i]} if group else set()
            if y[i] and r.random() > wrong: hits += 1; now = X[i, 0] + 7200; J = np.where(y & (X[:, 0] > now) & ((card == card[i]) | (group & (dev == dev[i]))) & ~np.isin(card, [c for c in blocked if blocked[c] < now]))[0]; J = J[X[J, 0] < X[i, 0] + 10 * 86400]; saved += A[J].sum() + A[i] * .5; [blocked.setdefault(card[j], now) for j in ([i] + (list(J) if group else []))]          # half of the payment itself can still be stopped
    return saved, hits / seen, seen
if __name__ == "__main__":
    n = ((day >= 25) & (p > .002) & (p < .9)).sum() / 35; print(f"35 days, about {n:.0f} uncertain payments a day, people for 40\n\nwho's looked at first?               | saved ₹ | of ten cases are real | per case ₹")
    for a, o, g in (("by chance", "chance", 0), ("the most probable ones", "probability", 0), ("probability × amount", "money", 0), ("  … one case per thief", "money", 1), ("what's still at stake, per thief", "money still at stake", 1)): R = [days(o, 40, bool(g), s) for s in range(3)]; s, h, k = np.mean(R, 0); print(f"{a:37}| {s:7,.0f} | {10 * h:21.1f} | {s / k:.0f}")
    print("\nhow many people are worth it? (a case costs ₹60)"); last = 0
    for c in (10, 20, 40, 80, 160): s, h, k = days("money still at stake", c, True); print(f"   {c:3} cases a day: saved ₹{s:9,.0f}, costs ₹{k * 60:9,.0f}, the last ones bring ₹{(s - last) / 35 / (c - (c // 2 if c > 10 else 0)):4.0f} each"); last = s
