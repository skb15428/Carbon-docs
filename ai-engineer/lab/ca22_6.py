# Purpose: 2,000 customers, 40 machines. One customer's agent has a bug that brings down every machine it lands on, and then it's started again on the next one. Who suffers? Everybody in one pot, firm groups, or: each customer gets four machines of his own mixture.
import random
from math import comb
def bad_day(way, customers=2000, machines=40, each=4, seed=0):          # which share of the others has no machine any more, or only half of his?
    r = random.Random(seed)
    if way == "one pot": M = [set(range(machines))] * customers
    elif way == "groups of four": M = [set(range(4 * (c % 10), 4 * (c % 10) + 4)) for c in range(customers)]
    else: M = [set(r.sample(range(machines), each)) for _ in range(customers)]
    bad = M[r.randrange(customers)]; rest = [len(m - bad) / len(m) for m in M]; return sum(x == 0 for x in rest) / customers, sum(0 < x <= .5 for x in rest) / customers
def loop(limits, seed=0):          # an agent in a loop at 23:00; noticed at 9 in the morning. How much does it cost?
    t = steps = money = 0.
    while t < 600:
        t += .15; steps += 1; money += .9 + .012 * min(steps, 400)          # every round reads what's gone before again
        if steps >= limits.get("steps", 1e9) or money >= limits.get("money", 1e9) or t >= limits.get("minutes", 1e9): break
    return t, money
if __name__ == "__main__":
    print("one customer brings down every machine he may use\n\nway                    | others completely without | others with half or less"); 
    for w in ("one pot", "groups of four", "four of his own mixture"): R = [bad_day(w, seed=s) for s in range(300)]; print(f"{w:23}| {sum(a for a, _ in R) / 300:25.2%} | {sum(b for _, b in R) / 300:.1%}")
    print(f"different mixtures of 4 out of 40: {comb(40, 4):,}"); print("\nan agent in a loop, 11 in the evening until 9 in the morning"); [print(f"   {n:26} stops after {t:5.0f} min, ₹{m:9,.0f}") for n, l in (("no limit", {}), ("200 steps", dict(steps=200)), ("₹100 per run", dict(money=100)), ("60 minutes", dict(minutes=60))) for t, m in [loop(l)]]
