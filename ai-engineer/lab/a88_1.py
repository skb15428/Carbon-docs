# Purpose: 95% per step sounds good. What's left after 10 steps, and what helps more: a better model, fewer steps, or a check after each step with a second attempt? Calculated, simulated, and then looked up in the real runs of the service-desk agent.
import random
from desk import TASKS, agent
print("each step right in        after 3   5   10   20   50 steps"); [print(f"{p:7.1%}              " + "".join(f"{p ** n:6.0%}" for n in (3, 5, 10, 20, 50))) for p in (.90, .95, .99, .999)]
def run(n, p, notice=0., again=1, r=None):                                    # notice: share of mistakes a check finds; again: how many second attempts
    calls = 0
    for _ in range(n):
        for k in range(again + 1):
            calls += 1; ok = r.random() < p
            if ok or r.random() >= notice: break                              # right, or wrong and nobody noticed
        else: return False, calls                                             # noticed, but not solved: it stops and says so
        if not ok: return False, calls
    return True, calls
print(f"\n{'10 steps, 20,000 runs':44} done | model calls")
for name, a in (("95% per step", (10, .95)), ("better model: 97%", (10, .97)), ("half the steps", (5, .95)), ("check finds 80%, one more attempt", (10, .95, .8, 1)), ("check finds 80%, two more attempts", (10, .95, .8, 2)), ("5 steps and check", (5, .95, .8, 1))): r = random.Random(1); R = [run(*a, r=r) for _ in range(20000)]; print(f"{name:44} {sum(o for o, _ in R) / 20000:4.0%} | {sum(c for _, c in R) / 20000:6.1f}")
if __name__ == "__main__":
    by = {}
    for t, n, ok in TASKS: a, tr, db = agent(t, examples=True, hints=True); by.setdefault(n, []).append(bool(ok(db, a)))
    print("\nreal runs of the tiny agent (topic 73), by the number of steps the task needs:"); [print(f"  {n} step{'s' if n > 1 else ' '}: {sum(v)} of {len(v)}") for n, v in sorted(by.items())]
