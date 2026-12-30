# Purpose: a project has six parts, each can turn out to be impossible, and then everything before it was for nothing. In which order? The rule fits on a slip: chance of failing ÷ days, largest first.
from itertools import permutations
PARTS = {"search finds the right terms": (.30, 6), "model answers rightly": (.25, 5), "read orders from the old system": (.35, 4), "nice chat window": (.02, 10), "sign-in and rights": (.05, 5), "privacy says yes": (.20, 2)}          # chance that it doesn't work, days
def expected(order): alive, d = 1., 0.; return [(d := d + alive * PARTS[p][1], alive := alive * (1 - PARTS[p][0])) for p in order][-1][0]
def wasted(order): alive, spent, w = 1., 0, 0.; return [(spent := spent + PARTS[p][1], w := w + alive * PARTS[p][0] * spent, alive := alive * (1 - PARTS[p][0])) for p in order][-1][1]
if __name__ == "__main__":
    show = ["nice chat window", "sign-in and rights", "search finds the right terms", "model answers rightly", "read orders from the old system", "privacy says yes"]; rule = sorted(PARTS, key=lambda p: -PARTS[p][0] / PARTS[p][1]); best = min(permutations(PARTS), key=expected); live = 1
    for p in PARTS: live *= 1 - PARTS[p][0]
    print("order by the rule:"); [print(f"   {p:33} {PARTS[p][0]:.0%} ÷ {PARTS[p][1]:2} days = {PARTS[p][0] / PARTS[p][1]:.3f}") for p in rule]
    print(f"\nall six work in {live:.0%} of the cases\n\norder                          | days spent on average | of those for nothing"); [print(f"{n:30} | {expected(o):21.0f} | {wasted(o):.0f}") for n, o in (("first what you can show", show), ("the risky part first", rule))]; print("best of all 720 orders, tried out:", f"{expected(best):.0f} days,", "the same as the rule" if abs(expected(best) - expected(rule)) < 1e-9 else "another one")
