# Purpose: what does a trained addition cost you, and what do you charge? Training's cheap and done in an hour. Then the addition lies there for years, and has to be ready within a second when the customer comes. Three price lists, 3,000 customers, a year.
import random
def year(plan, seed=0, n=3000):
    r = random.Random(seed); inn = cost = 0.; part = dict(training=0., hosting=0., answers=0.); lose = 0
    for _ in range(n):
        size = r.lognormvariate(1.6, 1.1); jobs = 1 + int(r.expovariate(1 / 2.5)); q = 0 if r.random() < .5 else r.paretovariate(.9) * 2000; q = min(q, 3e6); warm = q > 20_000          # million training tokens per job, jobs a year, answers a year; warm: always kept on a card
        t = jobs * (size * 3 * 11 + 25); h = 12 * (.17 * 2.1 * 3) + (12 * 160 if warm else q * .004); a = q * .011; c = t + h + a          # training: 3 rounds, ₹11 per million on our own cards, ₹25 for starting and the exam
        p = {"only training, ₹45 per million": jobs * max(360, size * 3 * 45) + q * .015, "+ ₹900 a month per addition": jobs * max(360, size * 3 * 45) + q * .015 + 10_800, "answers 30% dearer than the base": jobs * max(360, size * 3 * 45) + q * .035 + (0 if q else 0)}[plan]
        inn += p; cost += c; lose += p < c; part["training"] += t; part["hosting"] += h; part["answers"] += a
    return inn, cost, lose / n, part
if __name__ == "__main__":
    _, c, _, P = year("only training, ₹45 per million"); print("a year, 3,000 customers: costs ₹" + f"{c:,.0f}: " + ", ".join(f"{k} {v / c:.0%}" for k, v in P.items())); print("\nprice list                         | income, ₹ | left over | customers who cost more than they pay")
    for p in ("only training, ₹45 per million", "+ ₹900 a month per addition", "answers 30% dearer than the base"): i, c, l, _ = year(p); print(f"{p:35}| {i:9,.0f} | {(i - c) / i:9.0%} | {l:.0%}")
    print("\none job, 2,000 examples of 400 tokens, 3 rounds = 2.4 million tokens: on our cards ₹" + f"{2.4 * 11 + 25:.0f}, charged at least ₹360 (= the usual minimum of $4)")
