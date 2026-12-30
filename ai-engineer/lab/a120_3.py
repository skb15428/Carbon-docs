# Purpose: how do you see that a brief answer's wrong, without knowing the right one? Four signs: how sure the model was of its digits, whether three attempts say the same, what it says itself (“is that right?”), and how long the question is. Which one separates right from wrong best?
import numpy as np
from lab import p_yes
from tasks import again, cheap, make, number
def auc(s, ok): s, ok = np.array(s, float), np.array(ok); a, b = s[ok], s[~ok]; return float(((a[:, None] > b).mean() + .5 * (a[:, None] == b).mean()))          # take one right and one wrong answer: how often does the right one have the higher number?
def signs(X): C = [cheap(x) for x in X]; V = [[number(c["text"]), *(number(t) for t in again(x))] for x, c in zip(X, C)]; return C, {"sure of its digits": [c["sure"] for c in C], "three attempts agree": [v.count(v[0]) / 3 for v in V], "says itself “yes, right”": [p_yes(f"{x['q']}\nProposed answer: {number(c['text'])}\nIs the proposed answer correct? Answer yes or no.") for x, c in zip(X, C)], "question is short": [-len(x["q"]) for x in X]}
if __name__ == "__main__":
    X = make(); C, S = signs(X); ok = [c["ok"] for c in C]; print(f"{sum(ok)} right, {120 - sum(ok)} wrong\n\nsign                      | separates (0.5 = coin, 1 = perfect) | costs"); 
    for (n, s), k in zip(S.items(), ("nothing", "2 more attempts", "1 short question", "nothing")): print(f"{n:26}| {auc(s, ok):35.2f} | {k}")
    s = S["three attempts agree"]; print("\nthree attempts | how many | of these right"); [print(f"{n:15}| {sum(a == v for a in s):8} | {sum(o for a, o in zip(s, ok) if a == v) / max(1, sum(a == v for a in s)):.0%}") for n, v in (("all the same", 1.), ("two the same", 2 / 3), ("all different", 1 / 3))]
    w = [(x["q"][:88], number(c["text"]), x["want"]) for x, c, a in zip(X, C, s) if a == 1. and not c["ok"]]; print(f"\nthe dangerous ones, all three the same and wrong: {len(w)}, for example\n   “{w[0][0]}…” → three times {w[0][1]:.0f}, right is {w[0][2]}" if w else "")
