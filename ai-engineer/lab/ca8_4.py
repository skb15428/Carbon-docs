# Purpose: which claims may run through without a person? Paying wrongly costs money, refusing wrongly costs trust and a court case. 6,000 claims a day, a model that's right in most cases and says how sure it is. Rule: it may say yes, but never no.
import numpy as np
R = np.random.default_rng(0); N = 200_000; amount = np.exp(R.normal(9.6, .8, N)); ok = R.random(N) < .90          # ok: really has to be paid; 90%
s = np.where(ok, R.normal(2.3, 1.1, N), R.normal(-1.2, 1.3, N)); p = 1 / (1 + np.exp(-s))          # how sure the model is of “pay”
MIN, WAGE, DAY = 12, 5., 6000 / N          # a person needs 12 minutes, ₹5 a minute
def run(auto_yes, auto_no=None, blind=0.):          # blind: share of cases in which the person simply nods at what the model suggests
    yes = auto_yes(p, amount); no = np.zeros(N, bool) if auto_no is None else auto_no(p, amount) & ~yes; man = ~yes & ~no; nod = man & (R.random(N) < blind); wrong = nod & ((p > .5) != ok) | (man & ~nod & (R.random(N) < .02))
    paid = (yes & ~ok) | (wrong & ~ok); refused = (no & ok) | (wrong & ok); return yes.mean(), man.sum() * MIN / 60 * DAY, (amount * paid).sum() * DAY / 1e5, refused.sum() * DAY
if __name__ == "__main__":
    print("rule                                              | through without a person | hours a day | paid wrongly, ₹ lakh a day | refused wrongly, a day"); small = lambda p, a: (p > .9) & (a < 50_000)
    for n, a in {"a person looks at everything": (lambda p, a: p > 2,), "machine decides both ways": (lambda p, a: p > .5, lambda p, a: p <= .5), "yes if sure (90%), never no": (lambda p, a: p > .9,), "yes if sure and under ₹50,000, never no": (small,), "the same, but people just nod in 60%": (small, None, .6), "the same, model's opinion shown only afterwards": (small, None, .1)}.items(): y, h, m, f = run(*a); print(f"{n:49} | {y:24.0%} | {h:11,.0f} | {m:26.1f} | {f:,.0f}")
