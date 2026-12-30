# Purpose: a demo with five fine questions, everything right, applause. After the start the customer sees 71%. What would he have seen with 20 questions of his own? And how do you say what 14 out of 20 really mean?
from math import sqrt, comb
def wilson(k, n, z=1.96): p = k / n; c = p + z * z / 2 / n; w = z * sqrt(p * (1 - p) / n + z * z / 4 / n / n); return (c - w) / (1 + z * z / n), (c + w) / (1 + z * z / n)
if __name__ == "__main__":
    KINDS = [("known, easy", .45, .95), ("two things at once", .20, .55), ("not in the documents", .15, .30), ("old abbreviations", .20, .62)]; true = sum(s * r for _, s, r in KINDS)
    print("kind of question         share  right"); [print(f"{n:24} {s:.0%}    {r:.0%}") for n, s, r in KINDS]; print(f"in real life                    {true:.0%}\n")
    print(f"5 fine ones: chance that all are right {.95 ** 5:.0%}, in real life {true ** 5:.0%}"); print("20 drawn from last month's: right        " + "  ".join(f"{k}: {comb(20, k) * true ** k * (1 - true) ** (20 - k):.0%}" for k in range(11, 18)))
    for k, n in ((5, 5), (14, 20), (143, 200)): lo, hi = wilson(k, n); print(f"{k:3} of {n:3} → between {lo:.0%} and {hi:.0%}")
    print("\nhonest demo: his questions, drawn at random, mistakes left in, and what happens then: “I can't find that, I'll pass you on”")
