# Purpose: what's “good”? Whoever puts what's clicked on most at the top gets loud covers. Whoever counts minutes gets long films. One model that guesses several things at once, and a formula that weighs them. We can look into the viewers' heads: when are they glad afterwards?
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from tube import World
torch.manual_seed(0); torch.set_num_threads(2); W = World(); r = np.random.default_rng(2)
def rows(n):          # what the log knows: shown films with click, share watched, and in 1 of 20 cases an answer to “was it worth your time?”
    u, i = r.integers(W.nu, size=n), r.integers(W.ni, size=n); X = np.c_[W.U[u] + .1 * r.normal(size=(n, 10)), W.seen[i], (W.U[u] * W.I[i]).sum(1) + .15 * r.normal(size=n), np.log(W.minutes[i]), W.loud[i] + .3 * r.normal(size=n), avg[i]]; c = r.random(n) < W.p_click(u, i); w = np.clip(W.part(u, i) + .15 * r.normal(size=n), 0, 1) * c; g = (r.random(n) < W.glad(u, i)) & c; return X, c, w, g, c & (r.random(n) < .05), u, i
avg = W.part(r.integers(W.nu, size=(200, W.ni)), np.arange(W.ni)).mean(0) + .05 * r.normal(size=W.ni)          # how long others stayed with it: known from the log, the best sign of quality
class Many(nn.Module):          # one trunk, three heads
    def __init__(s, d): super().__init__(); s.t = nn.Sequential(nn.Linear(d, 96), nn.ReLU(), nn.Linear(96, 64), nn.ReLU()); s.h = nn.Linear(64, 3)
    def forward(s, x): return s.h(s.t(x))
if __name__ == "__main__":
    X, c, w, g, asked, *_ = rows(400_000); mu, sd = X.mean(0), X.std(0); T = lambda a: torch.tensor(np.asarray(a, dtype=np.float32)); X, c, w, g, asked = T((X - mu) / sd), T(c), T(w), T(g), T(asked); m = Many(X.shape[1]); o = torch.optim.Adam(m.parameters(), 2e-3); L = lambda a, b, k: (F.binary_cross_entropy_with_logits(a, b, reduction="none") * k).sum() / k.sum().clamp(min=1)
    for _ in range(1500): j = torch.randint(len(X), (2048,)); z = m(X[j]); (L(z[:, 0], c[j], torch.ones(2048)) + L(z[:, 1], w[j], c[j]) + .5 * L(z[:, 2], g[j], asked[j])).backward(); o.step(); o.zero_grad()          # share watched only counts after a click, “worth it” only if asked
    U = r.integers(W.nu, size=1500); res = {}; n = 300
    for u in U:          # 300 found ones per viewer, ten are shown
        I = np.argsort(-(W.fit(u, np.arange(W.ni)) + .25 * r.normal(size=W.ni)))[:n]; x = np.c_[np.repeat(W.U[u][None], n, 0), W.seen[I], W.fit(u, I) + .15 * r.normal(size=n), np.log(W.minutes[I]), W.loud[I] + .3 * r.normal(size=n), avg[I]]
        with torch.no_grad(): pc, pw, pg = torch.sigmoid(m(T((x - mu) / sd))).numpy().T
        for name, s in (("clicks", pc), ("minutes watched", pc * pw * W.minutes[I]), ("share watched", pc * pw), ("worth my time", pc * pg), ("click × share^0.5 × worth × little minutes", pc * pw ** .5 * pg * np.log(1 + W.minutes[I]) ** .3), ("(who could read minds)", W.p_click(u, I) * W.glad(u, I))):
            t = I[np.argsort(-s)[:10]]; k = W.p_click(u, t); res.setdefault(name, []).append((k.sum(), (k * W.part(u, t) * W.minutes[t]).sum(), (k * W.glad(u, t)).sum(), (W.glad(u, t) * k).sum() / k.sum(), W.loud[t].mean(), np.median(W.minutes[t])))
    print("ten films shown. ordered by …              | clicks | minutes | glad about | of the clicks | loud covers | middle length"); [print(f"{k:43}| {a:6.2f} | {b:7.0f} | {c:10.2f} | {d:13.0%} | {e:11.2f} | {f:.0f} min") for k, v in res.items() for a, b, c, d, e, f in [np.mean(v, 0)]]
