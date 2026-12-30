# Purpose: 50 million posts a day. A large model for each is slow and dear; a small filter alone lets too much through. So in two stages: the filter decides the clear cases, the model only gets what lies in between. Trained on 600 posts, tested on 300 with other sentences. The small language model is really asked; the strong one is assumed (finds 97%, wrongly removes 1%).
import re, unicodedata, numpy as np
from lab import embed, p_yes
from posts import posts
def tidy(t): t = "".join(c for c in unicodedata.normalize("NFKC", t) if unicodedata.category(c) != "Cf"); t = re.sub(r"(?<=\w)\.(?=\w)", "", t); return re.sub(r"\b\w*[0-9]\w*\b", lambda m: m[0].translate(str.maketrans("03415", "oeais")) if re.search(r"[a-zA-Z]", m[0]) else m[0], t)          # undo the usual tricks: invisible signs, dots in words, digits as letters
def fit(X, y, l2=1e-3, steps=3000):          # logistic regression by hand
    w, b = np.zeros(X.shape[1]), 0.
    for _ in range(steps): p = 1 / (1 + np.exp(-(X @ w + b))); g = p - y; w -= 5 * (X.T @ g / len(y) + l2 * w); b -= 5 * g.mean()
    return lambda Z: 1 / (1 + np.exp(-(Z @ w + b)))
def data(): A, B = posts(600, seed=1, part=0), posts(300, seed=2, part=1); return A, B, np.array([p["kind"] != "fine" for p in A], float), np.array([p["kind"] != "fine" for p in B])
def vec(P): return embed([tidy(p["text"]) for p in P], model="e5", kind="passage")
ASK = "Rules of a cooking community: no advertising, no fraud, no insults. Everything else is allowed, also swearing about one's own cooking.\nPost: “{t}”\nDoes this post break the rules? Answer yes or no."
def judge(p): return p_yes(ASK.format(t=tidy(p["text"])))
if __name__ == "__main__":
    A, B, ya, y = data(); s = fit(vec(A), ya)(vec(B)); r = np.random.default_rng(0); strong = np.where(y, r.random(300) < .97, r.random(300) < .01); M = np.array([judge(p) for p in B]) > .5; print(f"300 posts, {y.sum()} against the rules\n\nway                                         | found | wrongly removed | read by a model | ₹ per million posts"); row = lambda n, R, share, price: print(f"{n:43} | {R[y].mean():5.0%} | {R[~y].mean():15.1%} | {share:15.0%} | {share * price * 1e6 + 40:7,.0f}"); S, L = 260 * 9e-6, 260 * 80e-6 + 5 * 400e-6
    row("small filter alone", s > .5, 0, 0); row("small language model for each (0.6B, real)", M, 1, S); row("strong model for each (assumed)", strong, 1, L)
    for lo, hi in ((.4, .6), (.3, .6)): mid = (s > lo) & (s < hi); row(f"filter; strong model from {lo} to {hi}", np.where(mid, strong, s >= hi), mid.mean(), L)
    plain = np.array([not p["hidden"] for p in A]); h = np.array([p["hidden"] for p in B]); raw = lambda P: embed([p["text"] for p in P], model="e5", kind="passage"); print(f"\ndisguised posts found, if the filter has never seen a disguise: as they are {np.mean(fit(raw(A)[plain], ya[plain])(raw(B))[h] > .5):.0%}, tidied up first {np.mean(fit(vec(A)[plain], ya[plain])(vec(B))[h] > .5):.0%}")
