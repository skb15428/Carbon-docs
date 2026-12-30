# Purpose: the bill for the month is out by 0.02%. Wonderful? Five mistakes are hidden in it, and they cancel each other out. The same data, compared in three ways: only the total, per day, per day and model and region. Against a second witness: the counter of the machines themselves.
import random
from collections import defaultdict
def month(seed=0):
    r = random.Random(seed); true, book = defaultdict(int), defaultdict(int)
    for d in range(30):
        for m in ("small", "large", "picture"):
            for g in ("Mumbai", "Pune", "Delhi", "Chennai"):
                n = int(r.gauss({"small": 90, "large": 40, "picture": 6}[m], 3) * 1e6); true[d, m, g] = n; k = n * (1 + r.gauss(0, .0002))          # a little noise is always there: cut-off answers, clocks
                if (m, g) == ("large", "Delhi") and d == 7: k *= 1.25          # a batch delivered twice
                if (m, g) == ("small", "Chennai") and 11 <= d <= 12: k *= .94          # one machine didn't report
                if m == "picture" and d >= 20: k *= .92          # new version counts pictures differently
                if (m, g) == ("small", "Pune") and d == 25: k *= 1.12          # an experiment was charged as well
                if (m, g) == ("large", "Mumbai") and d >= 28: k *= 1.03          # words of a cancelled answer counted
                book[d, m, g] = int(k)
    return true, book
def compare(true, book, key, limit=.005):          # which groups differ by more than half a per cent?
    A, B = defaultdict(int), defaultdict(int); [(A.__setitem__(key(k), A[key(k)] + v), B.__setitem__(key(k), B[key(k)] + book[k])) for k, v in true.items()]; return {k: B[k] / A[k] - 1 for k in A if abs(B[k] / A[k] - 1) > limit}
FOUND = {"a batch twice": lambda K: any(k == (7,) or k[:1] == (7,) and "large" in k for k in K), "machine silent": lambda K: any(k[0] in (11, 12) and (len(k) == 1 or "Chennai" in k) for k in K), "pictures counted differently": lambda K: any(k[0] >= 20 and "picture" in k for k in K), "experiment charged": lambda K: any(k[0] == 25 and (len(k) == 1 or "Pune" in k) for k in K), "cancelled answers": lambda K: any(k[0] >= 28 and (len(k) == 1 or "Mumbai" in k) for k in K)}
if __name__ == "__main__":
    t, b = month(); T, B = sum(t.values()), sum(b.values()); print(f"month: machines {T:,} tokens, book {B:,} = {B / T - 1:+.3%}\n\ncompared                        | groups | alarms | mistakes found")
    for n, key in (("only the total of the month", lambda k: ("all",)), ("per day", lambda k: (k[0],)), ("per day, model and region", lambda k: k)): K = compare(t, b, key); f = [] if key((0, 0, 0)) == ("all",) else [x for x, g in FOUND.items() if g(K)]; print(f"{n:32}| {len({key(k) for k in t}):6} | {len(K):6} | {len(f)} of 5  {', '.join(f)}")
    K = compare(t, b, lambda k: k); wrong = sum(abs(b[k] - t[k]) for k in K); print(f"\nreally booked wrongly: {wrong:,} tokens = {wrong / T:.2%} of the month, though the total's only out by {abs(B / T - 1):.2%}\nthe largest: ", ", ".join(f"day {k[0] + 1} {k[1]} {k[2]} {v:+.0%}" for k, v in sorted(K.items(), key=lambda x: -abs(x[1]))[:3]))
