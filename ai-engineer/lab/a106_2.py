# Purpose: three ways to form groups. Static: 32 people get in, and nobody gets out until the last one has finished. Dynamic: the same, but it doesn't wait long for the bus to fill up. Continuous: at every token somebody may get in or out. The same people, the same server.
from gpusim import report, run, work
print("people arrive at 2 per second\n" + f"{'':42} first token: middle, slowest 5% | total: middle | tokens/s | served in time")
for n, k in (("one after the other", dict(mode="one")), ("static, groups of 32, waits until full", dict(mode="static", batch=32, wait=60.)), ("dynamic, up to 32, waits at most 0.2 s", dict(mode="static", batch=32, wait=.2)), ("continuous", dict(mode="continuous"))):
    q = report(run(work(2, 240, 1), until=300, **k), 240); print(f"{n:42} {q['ttft']:12.2f} s, {q['ttft95']:10.2f} s | {q['e2e']:10.1f} s | {q['tps']:8.0f} | {q['ok'] * q['n'] / q['all']:.0%}")
R = work(2, 240, 1)[:32]; L = sorted(r.out for r in R); print(f"\nwhy? in a group of 32 the longest answer has {L[-1]} tokens, the middle one {L[16]}: {1 - sum(L) / (32 * L[-1]):.0%} of the seats travel empty")
print("\nhow many people per second does each way manage with 95% served in time?")
for n, k in (("dynamic", dict(mode="static", batch=32, wait=.2)), ("continuous", {})):
    a, b = .05, 8.
    for _ in range(7): m = (a * b) ** .5; q = report(run(work(m, 200, 0), until=260, **k), 200); a, b = (m, b) if q["ok"] * q["n"] / q["all"] >= .95 else (a, m)
    print(f"  {n:12} {a:.1f}")
