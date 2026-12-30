# Purpose: the eval plan in the doc: how good is good enough, on how many cases do we see that, and what do we do for which result? The three sentences are written BEFORE the first line of code.
import math
def cases(p, d, power=.8): z = 1.96 + .8416; return math.ceil(z * z * 2 * p * (1 - p) / d ** 2)          # per variant, to see a difference of d
def band(p, n): return 1.96 * math.sqrt(p * (1 - p) / n)
BAR = {"right": (.85, .78), "wrong information": (.01, .02), "answers within 3 s (95%)": (3.0, 4.0)}          # go from, stop at
def decide(r):
    if r["wrong information"] > BAR["wrong information"][1] or r["right"] < BAR["right"][1]: return "stop, back to the search"
    if r["right"] >= BAR["right"][0] and r["wrong information"] <= BAR["wrong information"][0] and r["answers within 3 s (95%)"] <= 3: return "on to 5% of the customers"
    return "one more round (at most two), then decide"
if __name__ == "__main__":
    print("how many cases are needed to see …"); [print(f"   {p:.0%} against {p + d:.0%}: {cases(p, d):6,} per variant") for p, d in ((.80, .10), (.80, .05), (.80, .02))]
    print("\nwith 300 cases 85% means:", f"{.85 - band(.85, 300):.0%} to {.85 + band(.85, 300):.0%}", "| 0 wrong of 300 means: up to", f"{3 / 300:.0%}\n")
    for n, r in (("week 4", {"right": .81, "wrong information": .012, "answers within 3 s (95%)": 2.8}), ("week 6", {"right": .87, "wrong information": .007, "answers within 3 s (95%)": 2.9}), ("if it goes badly", {"right": .74, "wrong information": .03, "answers within 3 s (95%)": 2.1})): print(f"{n:17} {r['right']:.0%} right, {r['wrong information']:.1%} wrong → {decide(r)}")
