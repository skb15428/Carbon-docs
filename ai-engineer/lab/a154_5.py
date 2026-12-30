# Purpose: people click on what's at the top, because it's at the top. Whoever learns from clicks thinks that position 1 is always the best. Ten products, of which the best starts at position 8: does it ever get to the top? Once simply counted, once with the position calculated out.
import numpy as np
SEEN = np.array([1, .72, .52, .40, .31, .25, .20, .16, .13, .11])          # share of people who even look at position 1, 2, 3 …
LIKE = np.array([.13, .12, .11, .10, .10, .09, .09, .22, .08, .06])          # share of those who look that also click: product 8 is by far the best
def weeks(fair, n=12, people=20_000, seed=0):
    r = np.random.default_rng(seed); order = np.arange(10); C, S, way = np.zeros(10), np.zeros(10), []
    for _ in range(n): click = r.binomial(r.binomial(people, SEEN), LIKE[order]); C[order] += click; S[order] += people * (SEEN if fair else 1); order = np.argsort(-C / S); way.append(int(np.flatnonzero(order == 7)[0]) + 1)
    return way, (SEEN * LIKE[order]).sum() * people
def look_rate(seed=1, people=20_000): r = np.random.default_rng(seed); o = np.array([r.permutation(10) for _ in range(people)]); s = (r.random((people, 10)) < SEEN * LIKE[o]).mean(0); return s / s[0]          # products shuffled: what's left of the difference is the position alone
if __name__ == "__main__":
    print("place of the best product after week 1, 2, 3 …"); [print(f"   {n:26} {w}   clicks a week: {c:,.0f}") for n, (w, c) in (("clicks simply counted", weeks(False)), ("position calculated out", weeks(True)))]
    print("\nwhere do the numbers for the positions come from? Show a few people a shuffled list:\n   estimated:", " ".join(f"{x:.2f}" for x in look_rate()), "\n   true:     ", " ".join(f"{x:.2f}" for x in SEEN))
