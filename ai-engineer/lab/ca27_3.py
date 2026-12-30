# Purpose: a film that was uploaded a minute ago, and a viewer who came in a minute ago. Nobody knows anything about either. How far does looking at the film get you, how many viewers does it take until the numbers are better, and what do you ask a newcomer?
import numpy as np
from tube import World, SUB, unit
W = World(seed=3); r = np.random.default_rng(3)
def new_films(n=400, trials=(0, 20, 50, 100, 300, 1000, 5000)):          # guess how a new film does with the RIGHT viewers: from what can be seen, from the first viewers, from both
    new = r.choice(W.ni, n, replace=False); old = np.setdiff1d(np.arange(W.ni), new); fans = [np.argsort(-W.fit(np.arange(W.nu), i))[:300] for i in new]; true = np.array([W.p_click(f, i).dot(W.glad(f, i)) / 300 for f, i in zip(fans, new)])
    X = np.c_[W.seen, W.loud, np.log(W.minutes), np.ones(W.ni)]; fo = np.array([(lambda f: W.p_click(f, i).dot(W.glad(f, i)) / 300)(np.argsort(-W.fit(np.arange(W.nu), i))[:300]) for i in old[:2500]]); w = np.linalg.solve(X[old[:2500]].T @ X[old[:2500]] + np.eye(X.shape[1]), X[old[:2500]].T @ fo); look = X[new] @ w; err = np.mean((look - true) ** 2); a = max(3., look.mean() * (1 - look.mean()) / err)          # a: how many viewers is looking worth?
    corr = lambda x: np.corrcoef(x, true)[0, 1] if np.std(x) > 0 else 0.
    print(f"400 new films: how well does the guess agree with what's true? (1 = perfectly). Looking is worth as much as {a:.0f} viewers\nshown to | only looking | only counting | both"); 
    for k in trials: s = r.binomial(k, np.clip(true, 0, 1)) if k else np.zeros(n); print(f"{k:8,} | {corr(look):12.2f} | {corr(s / max(k, 1)):13.2f} | {corr((s + a * look) / (k + a)):.2f}")
def newcomer(way, steps=20, n=500):          # suggest ten at a time; how many of ten is he glad about in round 1, 2, 5, 10, 20?
    out = np.zeros((n, steps)); S = np.array([W.I[W.sub == k].mean(0) for k in range(20)]); share = W.taste.mean(0); best = [np.where(W.sub == k)[0][np.argsort(-(W.quality - W.loud)[W.sub == k])[:60]] for k in range(20)]
    for a, u in enumerate(r.choice(W.nu, n, replace=False)):
        yes, no = share * 6 + 1e-3, np.full(20, 6.) ; 
        if way == "asks for three subjects": t = np.argsort(-W.taste[u])[:3]; yes[t] += [9, 7, 6]
        for s in range(steps):
            if way == "the best known ones": P = share * 3
            else: P = r.beta(yes, no) if way != "learns, but tries nothing" else yes / (yes + no)
            K = np.argsort(-P)[:4] if way != "the best known ones" else np.argsort(-share)[:4]; show = [i for k, m in zip(K, (4, 3, 2, 1)) for i in r.choice(best[k], min(m, len(best[k])), replace=False)]; c = r.random(len(show)) < W.p_click(u, np.array(show)); g = c & (r.random(len(show)) < W.glad(u, np.array(show))); out[a, s] = g.sum()
            for i, hit in zip(show, g): k = W.sub[i]; yes[k] += 3 * hit; no[k] += 1 * (not hit)
    return out.mean(0)
if __name__ == "__main__":
    new_films(); print("\na newcomer, ten suggestions per round, glad about … of them\nway                           | round 1 | round 2 | round 5 | round 10 | round 20"); [print(f"{w:30}| {x[0]:7.2f} | {x[1]:7.2f} | {x[4]:7.2f} | {x[9]:8.2f} | {x[19]:.2f}") for w in ("the best known ones", "learns, but tries nothing", "learns and tries things out", "asks for three subjects") for x in [newcomer(w)]]
