# Purpose: 400 changes in a quarter, 60 of them are bad, of four kinds. What does the exam before the release catch, what do the first 2% of real people, what does the whole house notice only later? And how many people get to feel it?
import random
KINDS = {"plainly worse": (30, .93, .85), "worse in one language": (12, .45, .55), "only with real questions": (12, .08, .80), "rare but bad": (6, .30, .20)}          # how many, caught by the exam, by the first 2% in one day
def quarter(gates, seed=0, users=100_000):
    r = random.Random(seed); hurt = stopped = through = false = 0
    for k, (n, exam, canary) in KINDS.items():
        for _ in range(n):
            if "exam" in gates and r.random() < exam * (1.6 if "parts" in gates and k == "worse in one language" else 1): stopped += 1; continue
            if "canary" in gates:
                hurt += users * .02
                if r.random() < canary: stopped += 1; continue
            through += 1; hurt += users * r.uniform(2, 6)          # noticed days later, by complaints
    for _ in range(340): false += ("exam" in gates and r.random() < .03) or ("canary" in gates and r.random() < .02)
    return stopped, through, hurt, false
if __name__ == "__main__":
    print("400 changes, 60 of them bad\n\nway                                  | stopped | got through | people who got a worse version | good ones held up")
    for n, g in (("nothing", ""), ("exam", "exam"), ("first 2% of the people", "canary"), ("exam, then 2%", "exam canary"), ("+ exam looks at each part", "exam canary parts")): R = [quarter(g.split(), s) for s in range(1000)]; a, b, c, d = (sum(x) / 1000 for x in zip(*R)); print(f"{n:37}| {a:7.1f} | {b:11.1f} | {c / 1e6:26.1f} million | {d:.0f}")
