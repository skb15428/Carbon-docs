# Purpose: 75% in the test set, what does the customer notice? The same versions, weighted by what customers really ask; and with 12% of questions of a kind that doesn't occur in the test set at all.
from evalset import VERSIONS, run
MIX = {"everyday": .35, "table": .30, "code and number": .08, "two sources": .15, "should refuse": .12}                      # shares in the traffic of a week (assumed)
kinds = list(MIX); print(f"{'':34} test set | as customers ask | with 12% of a new kind (0 right)"); best = {}
for v in VERSIONS:
    R = run(v); acc = {k: (lambda x: sum(x) / len(x))([r["ok"] for r in R if r["kind"] == k]) for k in kinds}; off = sum(r["ok"] for r in R) / len(R); on = sum(MIX[k] * acc[k] for k in kinds); best[v] = (off, on); print(f"{v:34} {off:8.0%} | {on:16.0%} | {on * .88:10.0%}")
print("\nshare of each kind: " + ", ".join(f"{k} {sum(r['kind'] == k for r in R) / len(R):.0%} in the set, {MIX[k]:.0%} of customers" for k in kinds)); print("order by test set: " + " > ".join(v[:2] for v in sorted(best, key=lambda v: -best[v][0])) + "\norder by customers: " + " > ".join(v[:2] for v in sorted(best, key=lambda v: -best[v][1])))
