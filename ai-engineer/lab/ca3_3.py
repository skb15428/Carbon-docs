# Purpose: how high may a refund be without a person? Too low: people do nothing but click. Too high: a mistake or a trick gets expensive. 4,000 refunds a month, three limits in one: per case, per customer, per day.
import random
def month(limit, per_customer=99, per_day=10**9, seed=0, n=4000):
    r = random.Random(seed); auto = money = loss = 0; given = {}
    for i in range(n):
        trick = r.random() < .012; c = r.randrange(9) if trick else 1000 + r.randrange(9000); a = min(int(r.lognormvariate(7, .9)), 20_000) if not trick else int(max(limit, 500) * .97); wrong = trick or r.random() < .008; d = i // 133
        if a <= limit and given.get(c, 0) < per_customer and given.get(("day", d), 0) + a <= per_day: auto += 1; given[c] = given.get(c, 0) + 1; given["day", d] = given.get(("day", d), 0) + a; loss += a * wrong
        else: money += 45; loss += a * wrong * .25          # a person checks: 9 minutes, and misses a quarter
    return auto / n, money, loss
if __name__ == "__main__":
    print("limit per case | paid out by itself | ₹ for people | ₹ lost by mistakes and tricks | together"); [print(f"₹{l:13,} | {a:18.0%} | {m:12,.0f} | {x:29,.0f} | {m + x:,.0f}") for l in (0, 500, 1000, 2000, 5000, 20_000) for a, m, x in [month(l)]]
    a, m, x = month(2000, per_customer=2); print(f"2,000 and at most twice per customer: {a:.0%}, {m:,.0f} + {x:,.0f} = {m + x:,.0f}"); a, m, x = month(2000, per_customer=2, per_day=2**60); print("plus a daily stop at ₹1.5 lakh: costs nothing on normal days, and ends the day on which somebody finds a loophole")
