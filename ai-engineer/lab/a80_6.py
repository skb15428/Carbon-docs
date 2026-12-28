# Purpose: the exercise. A plan as data: steps with dependencies. The program carries it out, side by side where possible, checks each step, and asks for a new plan only for what's left if something unexpected happens. The "planner" here is an ordinary function, so that you can test it all.
import time
from concurrent.futures import ThreadPoolExecutor
def execute(plan, do, replan, max_repairs=2, log=print):                      # plan: {name: (what, [needs …])}
    done, repairs, waves = {}, 0, 0
    problem = [n for n, (_, needs) in plan.items() if any(x not in plan for x in needs)]
    if problem: raise ValueError(f"unknown dependency in {problem}")
    while todo := [n for n in plan if n not in done]:
        ready = [n for n in todo if all(x in done for x in plan[n][1])]
        if not ready: raise ValueError(f"steps wait for each other in a circle: {todo}")
        waves += 1
        with ThreadPoolExecutor(8) as ex: results = dict(zip(ready, ex.map(lambda n: do(n, plan[n][0], done), ready)))
        good = {n: r for n, (ok, r) in results.items() if ok}; bad = {n: r for n, (ok, r) in results.items() if not ok}; done |= good; log(f"  wave {waves}: " + ", ".join([f"{n} ✓" for n in good] + [f"{n} ✗ ({r})" for n, r in bad.items()]))
        if bad:
            repairs += 1
            if repairs > max_repairs: return {"state": "handed over", "done": done, "problem": bad}
            new = replan(plan, done, bad); plan = {n: plan[n] for n in done} | {n: s for n, s in new.items() if n not in done}; log(f"  new plan for the rest: {', '.join(n for n in plan if n not in done)}")           # finished steps are kept
    return {"state": "finished", "done": done, "waves": waves}
WORLD = {"Goa": {"train": "sold out", "bus": "ok", "hotel": "ok"}}
def do(name, what, done): time.sleep(.1); r = WORLD["Goa"].get(what, "ok"); return r == "ok", r if r != "ok" else f"{what} booked"
def replan(plan, done, bad): return {**{n: s for n, s in plan.items() if n not in bad}, **{("bus" if n == "train" else n + "_2"): ("bus" if n == "train" else s[0], s[1]) for n, s in plan.items() if n in bad}, **{n: (w, ["bus" if x == "train" else x for x in needs]) for n, (w, needs) in plan.items() if "train" in needs}}
trip = {"dates": ("dates", []), "budget": ("budget", []), "train": ("train", ["dates", "budget"]), "hotel": ("hotel", ["dates", "budget"]), "taxi": ("taxi", ["train", "hotel"]), "mail": ("mail to the family", ["taxi"])}
print("a trip with six steps:"); t = time.time(); r = execute(trip, do, replan); print(r["state"], "in", r["waves"], f"waves, {time.time() - t:.1f} s; done:", ", ".join(r["done"]))
WORLD["Goa"]["bus"] = "strike"; print("\nand a strike:"); r = execute(trip, do, lambda p, d, b: p, max_repairs=2); print(r["state"], "→", r["problem"])
try: execute({"a": ("x", ["b"]), "b": ("y", ["a"])}, do, replan)
except ValueError as e: print("\na circle:", e)
