# Purpose: solution to the exercise: nDCG by hand (right ones further up count more) and a list that weighs fit against variety (MMR).
import numpy as np
def ndcg(shown, good, k=10): g = [1 / np.log2(i + 2) for i in range(k)]; best = sum(g[:min(k, len(good))]); return sum(g[i] for i, x in enumerate(shown[:k]) if x in good) / best if best else 0.
def mmr(fit, V, k, variety=.3):          # always takes the one that fits well and isn't like those chosen already
    left, out = list(range(len(fit))), []
    while left and len(out) < k: j = max(left, key=lambda i: (1 - variety) * fit[i] - variety * max((V[i] @ V[o] for o in out), default=0.)); out.append(j); left.remove(j)
    return out
if __name__ == "__main__":
    print("right ones at places 1 and 2: ", round(ndcg(["a", "b", "x", "y"], {"a", "b"}), 3)); print("the same at places 3 and 4:   ", round(ndcg(["x", "y", "a", "b"], {"a", "b"}), 3)); assert ndcg(["a", "b"], {"a", "b"}) == 1
    names, kind = ["kettle red", "kettle blue", "kettle green", "tea pot", "toaster"], np.array([[1, 0, 0], [1, 0, 0], [1, 0, 0], [.6, .8, 0], [0, 0, 1.]]); fit = [.95, .94, .93, .80, .70]
    for v in (0., .3, .6): print(f"variety {v}: ", [names[i] for i in mmr(fit, kind, 3, v)])
    assert mmr(fit, kind, 3, 0.) == [0, 1, 2] and len({names[i].split()[0] for i in mmr(fit, kind, 3, .6)}) == 3
