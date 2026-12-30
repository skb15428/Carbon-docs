# Purpose: a mistake has been in the calculation for 60 days and has to be computed anew. Twice, because the first attempt broke off. What does a step look like that you can run ten times without anything being counted twice?
import numpy as np
r = np.random.default_rng(0); ORDERS = {d: r.gamma(2, 500, r.integers(80, 120)) for d in range(60)}; TRUE = sum(v.sum() for v in ORDERS.values())
class Table:
    def __init__(s): s.rows = []
    def add(s, day, value): s.rows.append((day, value))          # appends: twice is twice
    def replace(s, day, value): s.rows = [x for x in s.rows if x[0] != day] + [(day, value)]          # overwrites the drawer of that day
    def total(s): return sum(v for _, v in s.rows)
def backfill(write, stop=None):
    for d in range(60):
        if d == stop: raise RuntimeError(f"broke off on day {d}")
        write(d, ORDERS[d].sum())
if __name__ == "__main__":
    print("two attempts: the first breaks off on day 41, the second runs through\nway of writing            | revenue in the table | right")
    for n in ("add", "replace"):
        T = Table()
        for stop in (41, None):
            try: backfill(getattr(T, n), stop)
            except RuntimeError: pass
        print(f"{'append' if n == 'add' else 'replace the day':25} | {T.total():20,.0f} | {T.total() / TRUE:.0%}")
    print("\nin what order? 60 days × 4 minutes, one after the other: 4 hours. 6 side by side: 40 minutes, but the database also has to serve the shop"); print("and don't forget what hangs on it: features → training → forecasts. The orchestrator knows the arrows (topic's first example)")
