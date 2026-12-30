# Purpose: the program learns from what's been watched, and what's been watched is what it suggested. Thirty weeks of this circle: what happens to the variety, and what does it wrongly take for “uninteresting” because it's never shown it?
import numpy as np
from tube import World
def circle(way, weeks=30, nu=1200, seed=5, shown=20, per=10):          # who gets the same subject for the third time in one evening is a bit tired of it: ×0.85 each time
    W = World(nu=nu, ni=3000, seed=seed); r = np.random.default_rng(seed); share = W.taste.mean(0); S = np.repeat((share * 8 + .4)[None], nu, 0); N = np.full((nu, 20), 8.); G = np.ones(W.ni) * .5; GN = np.ones(W.ni) * 4; out = []; by = [np.where(W.sub == k)[0] for k in range(20)]; views = np.zeros(W.ni)
    for w in range(weeks):
        glad = 0.; kinds = 0.; P = S / N
        for u in range(nu):
            p = P[u] + (0 if way == "circle" else .3 * np.sqrt(np.log(w + 2) / N[u]) if way == "curious" else 0); K = np.argsort(-p)[:3 if way == "circle" else 4]; q = [by[k][np.argsort(-(G[by[k]] / GN[by[k]] + (.0 if way == "circle" else .35 / np.sqrt(GN[by[k]])) + .02 * r.random(len(by[k]))))[:per * 2]] for k in K]; show = np.concatenate([r.choice(x, shown // len(K), replace=False) for x in q]); c = r.random(len(show)) < W.p_click(u, show); k = W.sub[show]; nth = np.array([(c[:a] & (k[:a] == k[a])).sum() for a in range(len(show))]); g = c & (r.random(len(show)) < W.glad(u, show) * .85 ** nth); glad += g.sum(); kinds += len(set(W.sub[show[c]])); np.add.at(views, show[c], 1)
            np.add.at(S[u], W.sub[show], 2.5 * g); np.add.at(N[u], W.sub[show], 1); np.add.at(G, show, g); np.add.at(GN, show, 1)
        S *= .97; N *= .97; out.append((glad / nu, kinds / nu))
    top = np.sort(views)[::-1]; fav = np.argsort(-W.taste, 1)[:, 1]; missed = np.mean([W.taste[u, fav[u]] > .15 and N[u, fav[u]] < 12 for u in range(nu)]) / np.mean([W.taste[u, fav[u]] > .15 for u in range(nu)])
    return out, top[:30].sum() / top.sum(), (GN <= 4.5).mean(), missed
if __name__ == "__main__":
    print("way         | glad about per visit: week 1 | week 10 | week 30 | different subjects | top 1% of the films get | never shown | second favourite subject never found")
    for w in ("circle", "curious"): o, t, n, m = circle(w); print(f"{w:12}| {o[0][0]:28.2f} | {o[9][0]:7.2f} | {o[29][0]:7.2f} | {o[29][1]:18.1f} | {t:23.0%} | {n:11.0%} | {m:.0%}")
