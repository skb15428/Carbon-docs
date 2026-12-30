# Purpose: when does it pay to try the cheap one first? If the dear one's only twice as dear, hardly ever; if it's ten times as dear, nearly always. And saving isn't everything: a wrong answer costs something as well. From which damage on is which way the cheapest? With the numbers measured before.
from a120_2 import CHECKS, cascade
from tasks import cheap, dear, make
RUPEES = 400 / 1e6          # ₹ per written token
def pays(ratio, up, check=0.): return (1 + check + up * ratio) / ratio          # cost of the cascade compared with “always the dear one”; 1 = the same
def total(cost, right, damage): return cost + (1 - right) * damage
if __name__ == "__main__":
    print("cost of “cheap first” against “always dear” = 100%\n\ndear one is … times as dear | " + " | ".join(f"{u:4.0%} go on" for u in (.1, .3, .5, .8))); [print(f"{q:27} | " + " | ".join(f"{pays(q, u):10.0%}" for u in (.1, .3, .5, .8))) for q in (2, 5, 10, 30)]
    X = make(); C, D = [cheap(x) for x in X], [dear(x) for x in X]; m = lambda L, k: sum(x[k] for x in L) / 120; W = {"all brief": (m(C, "ok"), m(C, "n")), "unsure → long": cascade(X, CHECKS["unsure of a digit (under 0.6)"])[:2], "steps 1, 2 brief": (sum((c if x["level"] < 3 else d)["ok"] for x, c, d in zip(X, C, D)) / 120, sum((c if x["level"] < 3 else d)["n"] for x, c, d in zip(X, C, D)) / 120), "all long": (m(D, "ok"), m(D, "n"))}
    print("\nway              | ₹ per question | right | " + " | ".join(f"a mistake costs ₹{d}" for d in (0, .5, 2, 25))); T = {d: min(W, key=lambda n: total(W[n][1] * RUPEES, W[n][0], d)) for d in (0, .5, 2, 25)}
    for n, (r, t) in W.items(): print(f"{n:17}| {t * RUPEES:14.3f} | {r:5.0%} | " + " | ".join(f"{total(t * RUPEES, r, d):17.3f}{'*' if T[d] == n else ' '}" for d in (0, .5, 2, 25)))
    r1, t1 = W["all brief"]; r2, t2 = W["steps 1, 2 brief"]; print(f"\n* = cheapest. The switch from “all brief” pays once a mistake costs more than ₹{(t2 - t1) * RUPEES / (r2 - r1):.2f}")
