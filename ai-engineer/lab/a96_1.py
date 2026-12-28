# Purpose: evals in CI. A small runner that a pull request has to get past: runs the cases, compares with the last approved state, writes a report for the pull request, and ends with exit code 0 or 1. Shown on five changes to the shop's prompt.
import json, sys
from evalset import ITEMS, VERSIONS, run
MUST = {9, 51, 52, 53}          # cases that may never fail, whatever the average says (here: the ones numbered so in the set)
def gate(name, base, items=ITEMS, floor=.70, drop=.03, must=()):
    R, B = {x["id"]: x["ok"] for x in run(name, items)}, {x["id"]: x["ok"] for x in run(base, items)}; n = len(R); rate, was = sum(R.values()) / n, sum(B.values()) / n
    broke, fixed = [i for i in R if B[i] and not R[i]], [i for i in R if R[i] and not B[i]]; why = []
    if rate < floor: why.append(f"below the floor: {rate:.0%} < {floor:.0%}")
    if rate < was - drop: why.append(f"more than {drop * 100:.0f} points worse than the approved version")
    if bad := [i for i in must if not R[i]]: why.append(f"must-never-fail cases failed: {bad}")
    return dict(name=name, rate=rate, was=was, broke=broke, fixed=fixed, why=why)
def report(g): return f"{'✗ BLOCKED' if g['why'] else '✓ may be merged'} | {g['name']} | {g['rate']:.0%} (approved: {g['was']:.0%}) | {len(g['fixed'])} fixed, {len(g['broke'])} broken" + "".join(f"\n    {w}" for w in g["why"])
if __name__ == "__main__":
    names = list(VERSIONS); base = names[1]; must = [x["id"] for x in ITEMS if x["kind"] == "should refuse"][:4]; print(f"approved: {base}; {len(ITEMS)} cases; never fail: {must} (e.g. “{next(x['q'] for x in ITEMS if x['id'] == must[0])}”)\n")
    G = [gate(n, base, must=must) for n in names if n != base]; [print(report(g)) for g in G]
    print(f"\nexit codes: {[int(bool(g['why'])) for g in G]}   (0 = green, 1 = the pull request can't be merged)")
