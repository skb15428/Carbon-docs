# Purpose: credit that runs out. 100 free ones until the end of December, 500 bought until June, 50 as an apology until Friday. From which pot is taken first? A question asked in many interviews. Three orders, 3,000 random customers, and the proof that one of them can't be beaten.
import random
def spend(grants, uses, order):          # grants: (amount, from, until), uses: (day, amount); returns (paid from credit, expired)
    P = [[a, f, u] for a, f, u in grants]; paid = 0
    for d, x in uses:
        L = [p for p in P if p[1] <= d <= p[2] and p[0]]; L.sort(key={"runs out first": lambda p: p[2], "oldest first": lambda p: p[1], "largest first": lambda p: -p[0]}[order])
        for p in L: k = min(p[0], x); p[0] -= k; x -= k; paid += k
    return paid, sum(p[0] for p in P)
def best(grants, uses):          # the best possible, found without a rule: a flow network (which use is paid from which pot?)
    import numpy as np
    from scipy.optimize import linprog
    E = [(i, j) for i, (a, f, u) in enumerate(grants) for j, (d, x) in enumerate(uses) if f <= d <= u]
    if not E: return 0
    A = np.zeros((len(grants) + len(uses), len(E)))
    for k, (i, j) in enumerate(E): A[i, k] = A[len(grants) + j, k] = 1
    return round(-linprog(-np.ones(len(E)), A, [a for a, *_ in grants] + [x for _, x in uses], method="highs").fun)
def customer(r): return [(r.randrange(20, 300), f := r.randrange(0, 60), f + r.choice([5, 14, 30, 90])) for _ in range(r.randrange(2, 6))], sorted((r.randrange(0, 90), r.randrange(5, 80)) for _ in range(r.randrange(5, 20)))
if __name__ == "__main__":
    G, U = [(100, 0, 30), (500, 0, 180), (50, 10, 14)], [(5, 60), (12, 60), (28, 60), (40, 100)]; print("pots: 100 until day 30, 500 until day 180, 50 from day 10 to 14 | used: 60 on the days 5, 12 and 28, 100 on day 40")
    for o in ("runs out first", "oldest first", "largest first"): a, left = spend(G, U, o); late = spend(G, U + [(180, 10_000)], o)[0] - a; print(f"   {o:15}: paid {a}, still good on day 180: {late}, run out unused: {650 - a - late}")
    r = random.Random(0); C = [customer(r) for _ in range(3000)]; top = [best(g, u) for g, u in C]; print("\n3,000 random customers\norder           | paid from credit | as good as the best possible | expired, a customer")
    for o in ("runs out first", "oldest first", "largest first"): R = [spend(g, u, o) for g, u in C]; print(f"{o:15} | {sum(a for a, _ in R):16,} | {sum(a == t for (a, _), t in zip(R, top)) / 3000:28.1%} | {sum(b for _, b in R) / 3000:.0f}")
    print(f"best possible   | {sum(top):16,} |")
