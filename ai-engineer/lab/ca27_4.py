# Purpose: tonight Asha's repairing a tap. Yesterday she watched dance. How old may the picture be that the program has of her? Once from last night, once an hour old, once a few seconds. And the quiet mistake: features that are calculated differently in training than when serving.
import numpy as np
from tube import World
W = World(seed=4); r = np.random.default_rng(4)
def evening(delay, n=700, films=30, half=None):          # each evening has two or three moods of its own, each lasting about 12 films; delay: how many films late does the program learn what's been watched?
    good = []
    for u in r.choice(W.nu, n, replace=False):
        P = np.argsort(-W.taste[u])[:4]; old = W.U[u]; H, mood, left = [], None, 0
        for t in range(films):
            if left == 0: mood = W.T[r.choice(P) if r.random() < .6 else r.integers(20)]; left = 6 + r.integers(12)
            left -= 1; known = H[:max(0, t - delay)] if delay < 999 else []; q = old.copy()
            if known: w = .75 ** np.arange(len(known))[::-1]; q = .45 * old + (w[:, None] * np.array(known)).sum(0) / w.sum()
            q = q / np.linalg.norm(q); C = r.integers(W.ni, size=800); top = C[np.argsort(-(W.I[C] @ q))[:10]]; now = .3 * W.U[u] + .7 * mood; now = now / np.linalg.norm(now); s = W.I[top] @ now; good.append(1 / (1 + np.exp(3.4 - 4 * s)).mean()); i = C[np.argmax(W.I[C] @ now + .1 * r.gumbel(size=800))]; H.append(W.I[i])          # he watches something that suits the mood, wherever he found it
    return np.mean(good)
def skew(n=60_000):          # “share of films watched to the end, last 7 days”: training calculates it over whole days, serving over the last 7 × 24 h, and there empty = 0 instead of unknown
    true = r.beta(4, 3, n); k = r.poisson(6, n); seen = np.where(k > 0, r.binomial(k, true) / np.maximum(k, 1), np.nan); train = np.where(np.isnan(seen), np.nanmean(seen), seen); serve = np.where(k < 3, 0., seen)          # a different programmer, a different rule: under 3 films nothing
    fit = np.cov(train, true)[0, 1] / train.var(); f = lambda x: true.mean() + fit * (x - train.mean()); e = lambda x: np.sqrt(np.mean((f(x) - true) ** 2)); return e(train), e(serve), (np.abs(train - serve) > .01).mean()
if __name__ == "__main__":
    print("how late does the program learn of it         | clicks per ten suggestions"); base = None
    for n, d in (("tomorrow (nightly job)", 999), ("20 films later (about 2 hours)", 20), ("5 films later (about half an hour)", 5), ("one film later (a minute)", 1), ("at once", 0)): x = evening(d) ; base = base or x; print(f"{n:46}| {x:.2f}  {x / base - 1:+.0%}")
    a, b, c = skew(); print(f"\nthe same feature, two programs: {c:.0%} of the values differ. Mistake of the forecast {a:.3f} in training, {b:.3f} when serving ({b / a - 1:+.0%})\nremedy: when serving write the values into the log and train with exactly these")
    print(f"\nwhat must be fresh? the last films: seconds. Counters of a new film: minutes. Age, language, long-term taste: a day is enough")
