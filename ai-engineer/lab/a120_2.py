# Purpose: nobody's clairvoyant. So: answer briefly first, have a look whether that's good enough, and only if not think it over for long. What does it cost, what does it bring, and what does the check have to be like? Real answers to 120 sums.
from collections import Counter
from tasks import again, cheap, dear, make, number, tokens
def cascade(X, bad):          # bad(x, brief answer) → think it over? the brief answer's been paid for in any case
    right = cost = up = 0
    for x in X: c = cheap(x); b, extra = bad(x, c); y = dear(x) if b else c; up += b; right += y["ok"]; cost += c["n"] + extra + (y["n"] if b else 0)
    return right / len(X), cost / len(X), up / len(X)
def differ(x, c): A = again(x); return len({number(t) for t in A} | {number(c["text"])}) > 1, sum(tokens(t) for t in A)          # three attempts, not all the same?
CHECKS = {"never (all brief)": lambda x, c: (False, 0), "always": lambda x, c: (True, 0), "no number in it": lambda x, c: (number(c["text"]) is None, 0), "unsure of a digit (under 0.6)": lambda x, c: (c["sure"] < .6, 0), "three attempts differ": differ, "unsure, or they differ": lambda x, c: (True, 0) if c["sure"] < .35 else differ(x, c), "clairvoyant": lambda x, c: (not c["ok"], 0)}
if __name__ == "__main__":
    X = make(); D = [dear(x) for x in X]; print(f"all long: {sum(d['ok'] for d in D) / 120:.0%} right, {sum(d['n'] for d in D) / 120:.0f} tokens\n\nthinks it over when …         | right | tokens | how often")
    for n, f in CHECKS.items(): r, c, u = cascade(X, f); print(f"{n:30}| {r:5.0%} | {c:6.0f} | {u:.0%}")
