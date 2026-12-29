# Purpose: a queue for people who check. 400 cases a day come in, three people check 90 each. What happens to the queue, and how do you make the right cases come first? Plus: do two people see the same?
import numpy as np, heapq
def queue(days=30, per_day=400, people=3, each=90, order="first come", take=1.0, seed=0):
    r = np.random.default_rng(seed); Q, wait, bad_wait, n = [], [], [], 0
    for d in range(days):
        for _ in range(per_day):
            sev = r.choice([3, 2, 1], p=[.03, .17, .80])
            if r.random() < (1. if sev > 1 else take): n += 1; heapq.heappush(Q, ((n,) if order == "first come" else (-sev, n)) + (d, sev))
        for _ in range(people * each):
            if Q: *_, d0, sev = heapq.heappop(Q); wait.append(d - d0); sev == 3 and bad_wait.append(d - d0)
    return len(Q), np.mean(wait), np.mean(bad_wait), max(bad_wait)
if __name__ == "__main__":
    print("400 cases a day, 270 can be checked | left after 30 days | serious ones wait on average | at most"); [print(f"{n:35} | {(x := queue(**kw))[0]:18,} | {x[2]:22.1f} days | {x[3]} days") for n, kw in (("first come, first served", {}), ("serious ones first", dict(order="by damage")), ("+ only 40% of the harmless ones", dict(order="by damage", take=.4)))]
    r = np.random.default_rng(1); t = r.random(300) < .7; a = np.where(r.random(300) < .93, t, ~t); b = np.where(r.random(300) < .86, t, ~t); same = (a == b).mean(); pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean()); print(f"\ntwo people, 300 cases: the same in {same:.0%}, without chance (kappa) {(same - pe) / (1 - pe):.2f} → the {int((a != b).sum())} disagreements are the most valuable ones: each is a gap in the rule")
