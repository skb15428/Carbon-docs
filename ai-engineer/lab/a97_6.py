# Purpose: guardrails: numbers that aren't meant to improve but must not get worse. How many users does it take to notice that something rare has doubled? And how often does one of many guardrails ring for no reason?
from math import ceil, erf, sqrt
def need(p, q, z=1.64 + .84): return ceil(z * z * (p * (1 - p) + q * (1 - q)) / (q - p) ** 2)          # one-sided: only “worse” interests us
print(f"{'guardrail':34} normal | alarm at | users per group"); [print(f"{n:34} {p:6.2%} | {q:8.2%} | {need(p, q):,}") for n, p, q in (("asks for a person", .12, .14), ("breaks the chat off", .20, .23), ("answer takes longer than 5 s", .05, .06), ("complaint within a week", .010, .015), ("wrong refund promised", .0010, .0020), ("private data shown", .00001, .0001))]
print("\nseveral guardrails, each rings falsely in 5%: at least one rings although all is well"); [print(f"  {k:2}: {1 - .95 ** k:.0%}" + (f", with 5% / {k}: {1 - (1 - .05 / k) ** k:.0%}" if k > 1 else "")) for k in (1, 3, 5, 10, 20)]
def verdict(main, rails):          # main: (difference, error); rails: {name: (worse by, error, still allowed)}
    z = main[0] / main[1]; stop = [n for n, (d, s, ok) in rails.items() if d - 1.64 * s > 0 and d > ok]; open_ = [n for n, (d, s, ok) in rails.items() if n not in stop and d + 1.64 * s > ok]
    return "STOP: " + ", ".join(stop) if stop else ("not proven yet: " + ", ".join(open_)) if open_ else "roll out" if z > 1.96 else "no benefit seen"
CASES = {"resolved +2.1, everything else calm": ((2.1, .6), {"person": (.2, .4, 1.), "slow": (.1, .3, 1.)}), "resolved +2.4, but slower": ((2.4, .6), {"person": (.1, .4, 1.), "slow": (3.2, .4, 1.)}), "resolved +1.8, complaints unclear": ((1.8, .6), {"person": (.0, .4, 1.), "complaints": (.3, .6, .5)}), "resolved +0.3": ((.3, .6), {"person": (.1, .4, 1.)})}
print("\nin points, difference to the old version:"); [print(f"  {n:36} → {verdict(*c)}") for n, c in CASES.items()]
print("\nwhat a success costs:"); a, b = (.70, .11), (.72, .19); print(f"  old {a[0]:.0%} resolved at ₹{a[1]:.2f}, new {b[0]:.0%} at ₹{b[1]:.2f}: each additional resolved case costs ₹{(b[1] - a[1]) / (b[0] - a[0]):.2f}; a person costs ₹25 → worth it")
