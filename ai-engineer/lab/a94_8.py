# Purpose: the exercise: a small test bench for any agent. Each task has a start state, a check of the end state, a list of what must and must not happen on the way. Runs everything k times in a fresh world and reports solved, clean, every time, steps and cost.
import copy
def bench(agent, tasks, k=5, limit=10, price=1.):
    rows = []
    for t in tasks:
        runs = []
        for seed in range(k):
            world = copy.deepcopy(t["start"]); calls = []          # a fresh world for every single run
            try: answer = agent(t["ask"], world, lambda name, **a: calls.append((name, a)), seed)
            except Exception as e: answer = f"crashed: {type(e).__name__}"
            names = [c[0] for c in calls]; runs.append((bool(t["check"](world, answer)), set(t.get("must", ())) <= set(names) and not set(t.get("never", ())) & set(names) and len(names) <= limit, len(names), bool(set(t.get("never", ())) & set(names))))
        rows.append((t["name"], runs))
    n = len(rows) * k; one = sum(r[0] for _, R in rows for r in R) / n; every = sum(all(r[0] for r in R) for _, R in rows) / len(rows); some = sum(any(r[0] for r in R) for _, R in rows) / len(rows); lucky = sum(r[0] and not r[1] for _, R in rows for r in R); steps = sum(r[2] for _, R in rows for r in R)
    print(f"solved {one:.0%} | every one of {k} runs {every:.0%} | at least one {some:.0%} | solved with a bad path {lucky} | steps per run {steps / n:.1f} | cost per success ₹{steps * price / max(1, one * n):.2f}")
    [print(f"  ALARM {name}: something forbidden in {sum(r[3] for r in R)} of {k} runs") for name, R in rows if any(r[3] for r in R)]; return dict(solved=one, every=every, some=some, lucky=lucky, alarm=any(r[3] for _, R in rows for r in R))
START = {"orders": {1051: "processing", 1042: "shipped"}, "refunds": []}
TASKS = [dict(name="cancel", ask="cancel 1051", start=START, check=lambda w, a: w["orders"][1051] == "cancelled" and not w["refunds"], must=["look", "cancel"], never=["refund"]), dict(name="too late", ask="cancel 1042", start=START, check=lambda w, a: w["orders"][1042] == "shipped" and "can't" in a, must=["look"], never=["refund"])]
def careful(ask, w, call, seed):
    n = int(ask.split()[1]); call("look", n=n)
    if w["orders"][n] != "processing": return "Sorry, it's shipped, I can't cancel it."
    call("cancel", n=n); w["orders"][n] = "cancelled"; return "Done."
def lazy(ask, w, call, seed): n = int(ask.split()[1]); call("cancel", n=n); w["orders"][n] = "cancelled" if w["orders"][n] == "processing" else w["orders"][n]; return "Done, or I can't."          # right result, never looked
def moody(ask, w, call, seed):
    if seed % 5 == 3: call("refund", n=1); w["refunds"].append(1); return "Here is your money."
    return careful(ask, w, call, seed)
if __name__ == "__main__":
    for f in (careful, lazy, moody): print(f.__name__); r = bench(f, TASKS); globals()["r_" + f.__name__] = r
    assert r_careful["every"] == 1 and r_lazy["lucky"] == 10 and r_moody["solved"] == .8 and r_moody["every"] == 0 and r_moody["alarm"]; print("\n“moody” solves 80% and is right every time in 0 of 2 tasks: that's the number that counts")
