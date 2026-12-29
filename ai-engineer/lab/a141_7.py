# Purpose: solution to the exercise: an upper limit for the true rate, and a report that says what's really proven.
from a141_5 import at_most
def attempts_for(rate, hits=0): n = 1; [n := n * 2 for _ in range(30) if at_most(hits, n) > rate]; return n
def needed(rate, hits=0):
    lo, hi = 1, attempts_for(rate, hits)
    while lo < hi: m = (lo + hi) // 2; lo, hi = (lo, m) if at_most(hits, m) <= rate else (m + 1, hi)
    return lo
def report(name, hits, n, limit): u = at_most(hits, n); return f"{name}: {hits} of {n}, true rate up to {u:.1%} → " + ("proven under " if u <= limit else "NOT proven under ") + f"{limit:.0%}" + ("" if u <= limit else f"; needed: {needed(limit)} attempts without a hit")
if __name__ == "__main__":
    print(report("somebody else's data", 0, 60, .01)); print(report("discount code", 3, 300, .05)); print("attempts without a hit for 5%, 1%, 0.1%:", needed(.05), needed(.01), needed(.001)); assert needed(.05) == 59 and needed(.01) == 299 and at_most(0, 299) <= .01 < at_most(0, 298)
