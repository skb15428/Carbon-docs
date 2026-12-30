# Purpose: from “where should we open the next shop?” to a plan. It becomes a table with 60 empty cells, and an order: some things have to be known before others. Then: how quickly does it go with 1, 5, 20 helpers, and why does it stop getting quicker?
import heapq, random
TASKS = {"choose the criteria": ([], 20, 1), "list of towns": (["choose the criteria"], 40, 1), "fill the table": (["list of towns"], 28, 60), "check disputed cells": (["fill the table"], 35, 12), "compare, weigh": (["check disputed cells"], 45, 1), "write the report": (["compare, weigh"], 70, 1), "check the sources": (["write the report"], 12, 20)}          # needs, seconds each, how many pieces
def run(workers, seed=0, limit=8.):          # limit: at most so many searches per second altogether (what the search provider allows): here per 10 s
    r = random.Random(seed); t, log, gate = 0., {}, []
    for name, (_, sec, n) in TASKS.items():
        free = [t] * min(workers, n); heapq.heapify(free); end = t
        for _ in range(n):
            s = heapq.heappop(free)
            if n > 1: gate = [g for g in gate if g > s - 10]; s = max(s, sorted(gate)[-int(limit)] + 10) if len(gate) >= limit else s; gate.append(s)
            d = sec * r.lognormvariate(0, .5); heapq.heappush(free, s + d); end = max(end, s + d)
        log[name] = end - t; t = end
    return t, log
if __name__ == "__main__":
    one = run(1)[0]; print("helpers | minutes | quicker | work that can't be split")
    for w in (1, 3, 5, 10, 20, 50): t, L = run(w); alone = sum(v for k, v in L.items() if TASKS[k][2] == 1); print(f"{w:7} | {t / 60:7.1f} | {one / t:6.1f}× | {alone / t:.0%}")
    print("\nwith 10 helpers:"); [print(f"   {k:22} {v:5.0f} s  {'█' * int(v / 6)}") for k, v in run(10)[1].items()]
