# Purpose: “when will it be at 85%?” With normal software you add up the parts. With AI every attempt may fail, and then comes the next. We play the project 100,000 times and look at how far “the likely date” is from the real one.
import numpy as np
def project(n=100_000, seed=0, now=.72, goal=.85):
    r = np.random.default_rng(seed); x = np.full(n, now); t = np.zeros(n)
    for k in range(60): on = x < goal; hit = r.random(n) < .45 * .96 ** k; x += np.where(on & hit, r.gamma(2.2, .0155, n), 0); t += np.where(on, r.lognormal(1.35, .45, n), 0)          # an attempt: 45% bring something, later ones less; days: mostly 4, sometimes 10
    return t, x >= goal
def software(n=100_000, seed=0): r = np.random.default_rng(seed); return sum(r.lognormal(np.log(m), .25, n) for m in (5, 8, 4, 6, 7))
if __name__ == "__main__":
    t, ok = project(); plan = 5 * 4; s = software(); q = lambda v, p: np.sort(v)[int(p * len(v))]; print("                          | plan says | half are done by day | 85% by day | later than 1.5 × the plan"); print(f"normal software, 5 parts  | {30:9} | {q(s, .5):20.0f} | {q(s, .85):10.0f} | {(s > 45).mean():.0%}")
    d = np.where(ok, t, np.inf); print(f"“72 → 85%”, 5 ideas       | {plan:9} | {q(d, .5):20.0f} | {'never' if np.isinf(q(d, .85)) else format(q(d, .85), '.0f'):>10} | {(d > 30).mean():.0%}\n\nit never gets there in {(~ok).mean():.0%} of the cases. The plan had counted: five ideas, four days each, all of them work")
    print("why? of 10 attempts", "4 to 5 bring something, and the later ones bring less: the easy mistakes are gone")
