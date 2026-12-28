# Purpose: brakes. First: what does a limit per run bring, if a few runs go off the rails? Then: a service is down for ten minutes while 40 agents need it. With and without a circuit breaker: useless calls, waiting time, tokens burnt.
import random, statistics as st
r = random.Random(2); RUNS = [max(1, round(r.lognormvariate(2.2, .45))) if r.random() < .97 else r.randint(60, 400) for _ in range(5000)]; good = [n < 60 for n in RUNS]       # steps per run: 97% normal ones, 3% that never find an end (assumed)
cost = lambda n: n * (3000 * 80e-6 + 150 * 400e-6) + 1200 * n * (n - 1) / 2 * 8e-6                                           # rules + new text + history from the cache
total = sum(map(cost, RUNS)); print(f"5,000 runs, 3% go off the rails: median {st.median(RUNS):.0f} steps, ₹{cost(st.median(RUNS)):.2f}; the longest {max(RUNS)} steps, ₹{cost(max(RUNS)):,.0f}\nthe 3% cost {sum(cost(n) for n in RUNS if n >= 60) / total:.0%} of all the money\n\nlimit (steps) | cost altogether | good runs cut off")
for lim in (None, 100, 50, 30, 20, 12): print(f"{lim or 'none':>13} | ₹{sum(cost(min(n, lim or 10 ** 9)) for n in RUNS):13,.0f} | {sum(g and lim is not None and n > lim for n, g in zip(RUNS, good)):5} = {sum(g and lim is not None and n > lim for n, g in zip(RUNS, good)) / sum(good):.1%}")
class Breaker:                                                                # closed = calls go through; open = nothing goes through; after a pause ONE may try
    def __init__(self, fails=5, pause=30): self.fails, self.pause, self.bad, self.until = fails, pause, 0, -1
    def allows(self, now): return now >= self.until
    def result(self, ok, now):
        if ok: self.bad = 0
        else:
            self.bad += 1
            if self.bad >= self.fails: self.until = now + self.pause          # stays "bad": the next failure opens it again at once
def outage(breaker, agents=40, down=(60, 660), end=900, slow=5):              # each agent needs the service every 10 seconds; a call into the outage hangs for 5 s; the agent then asks the model what to do (2,500 tokens)
    r = random.Random(3); t = [r.random() * 10 for _ in range(agents)]; useless = wait = asked = first = 0
    while min(t) < end:
        i = min(range(agents), key=t.__getitem__); now = t[i]; bad = down[0] <= now < down[1]
        if breaker and not breaker.allows(now): t[i] = now + 10 + r.random(); continue      # says at once: "not available at the moment", the agent does something else or tells the customer
        if breaker: breaker.result(not bad, now)
        if bad: useless += 1; wait += slow; asked += 1; t[i] = now + slow + 2
        else: t[i] = now + 10 + r.random(); first = first or (now if now >= down[1] else 0)
    return useless, wait / 60, asked * 2500 * 80e-6, first - down[1]
print(f"\n{'service down for 10 minutes, 40 agents':40} useless calls | minutes spent waiting | ₹ for “what now?” | back in use after"); 
for n, b in (("without a circuit breaker", None), ("opens after 5 failures, tests every 30 s", Breaker())): u, w, c, f = outage(b); print(f"{n:40} {u:13,} | {w:21,.0f} | {c:17,.0f} | {f:5.0f} s")
