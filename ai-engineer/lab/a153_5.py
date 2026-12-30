# Purpose: five people label each picture, and they aren't equally good. Majority, or weigh them by how good they are? And how do you find out how good somebody is without knowing the right answer? Dawid and Skene, 1979, in ten lines; plus the price.
import numpy as np
def crowd(n=1500, seed=0, good=(.95, .93, .62, .60, .58)): r = np.random.default_rng(seed); t = r.random(n) < .3; return t, np.array([np.where(r.random(n) < g, t, ~t) for g in good]).T, good
def dawid(L, rounds=30):          # in turn: guess the truth from the people, then judge the people by the truth guessed
    p = L.mean(1)
    for _ in range(rounds): hit = np.clip([(p * L[:, j]).sum() / p.sum() for j in range(L.shape[1])], .01, .99); quiet = np.clip([((1 - p) * ~L[:, j]).sum() / (1 - p).sum() for j in range(L.shape[1])], .01, .99); a = p.mean(); up = np.log(a / (1 - a)) + np.where(L, np.log(hit / (1 - quiet)), np.log((1 - hit) / quiet)).sum(1); p = 1 / (1 + np.exp(-up))
    return p, hit, quiet
if __name__ == "__main__":
    t, L, good = crowd(); p, hit, quiet = dawid(L); print("person | really right in | estimated, without knowing the truth"); [print(f"{j + 1:6} | {g:15.0%} | {(hit[j] * .3 + quiet[j] * .7):.0%}") for j, g in enumerate(good)]
    print(f"\none person at random: {(L == t[:, None]).mean():.1%}   majority of five: {((L.mean(1) > .5) == t).mean():.1%}   weighted: {((p > .5) == t).mean():.1%}")
    gold = [j for j in range(5) if (L[:40, j] == t[:40]).mean() > .8]; print(f"40 test pictures with a known answer sort out: {[j + 1 for j in range(5) if j not in gold]}. The two that are left: {((L[:, gold].mean(1) > .5) == t).mean():.1%}, where they agree ({(L[:, gold].std(1) == 0).mean():.0%}): {((L[:, gold[0]] == t)[L[:, gold].std(1) == 0]).mean():.1%}")
    n = 10_000; print(f"\n10,000 pictures at ₹2 per label: five each ₹{n * 5 * 2:,}; two good ones, a third only if they disagree: ₹{n * 2 * (2 + .12):,.0f}")
