# Purpose: the exercise. Set each design's limits from measurements, not by guessing: the most that any correct run used, plus half again. Check that no correct run would be stopped, and how quickly a stuck agent would be.
import asyncio, math
import refund_agent as ra
from refund_data import TASKS
def use(r): return {"steps": len(r["path"]), "tool_calls": len(r["calls"]), "tokens": r["meter"]["tokens_in"] + r["meter"]["tokens_out"], "seconds": r["meter"]["seconds"]}
async def main():
    fine = True
    for design in ("workflow", "free"):
        R = [r for run in [await ra.run_all(design)] + [await ra.run_all(design, 0.7, s) for s in (1, 2, 3)] for r in run]; good = [use(r) for r in R if r["right"]]
        lim = {k: math.ceil(max(g[k] for g in good) * 1.5) for k in good[0]}
        if design == "free": lim["steps"] *= 2                                # each loop of the free agent is two graph steps: choose, then act
        over = [r for r in R if any(use(r)[k] > lim[k] for k in ("tool_calls", "tokens", "seconds"))]
        fine &= not any(r["right"] for r in over)
        print(f"{design}: {len(good)} correct runs of {len(R)}; most used by a correct run: " + ", ".join(f"{k} {max(g[k] for g in good):,}" for k in good[0]))
        print(f"  limits = that × 1.5: " + ", ".join(f"{k} {v:,}" for k, v in lim.items()) + f"\n  runs these limits would stop: {len(over)} (of them correct: {sum(r['right'] for r in over)})")
        async with ra.server() as c:
            app = ra.build_free(c); saved, real = dict(ra.LIMITS), ra.mchat
            def stuck(node, m, *a, **k): ra.M[0].model.append((node, 0., 0, 0)); return '{"tool": "find_order", "args": {"order": 9999}}'
            ra.mchat = stuck; ra.LIMITS.update(lim)
            try: r = await ra.run_task(c, app, TASKS[24]); print(f"  a stuck agent under these limits: stopped by '{r['stopped']}' after {len(r['calls']) - 1} failing calls, case {r['case']}\n")
            finally: ra.mchat = real; ra.LIMITS.update(saved)
    print("no correct run would be stopped by its design's limits" if fine else "some correct runs would be stopped: more headroom needed")
asyncio.run(main())
