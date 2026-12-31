# Purpose: a cost log line for every request, then the questions it answers: who spent what, on which model and provider, how fast; and a check that the log adds up to exactly what the providers will bill.
import asyncio, json, random, numpy as np
from collections import defaultdict
from providers import start_both
from gateway import Gateway, GatewayError, two_routes, PRICES

north, south = start_both(); north.reset(ms=60, token_ms=1, fail=.1); south.reset(ms=40, token_ms=1)
gw = Gateway(two_routes(north, south), cache=True)
async def traffic():
    r = random.Random(0); jobs = []
    for i in range(100): jobs.append(("asha", "small", f"Short question {r.randrange(40)} about delivery?", 40))
    for i in range(60): jobs.append(("ravi", "large", "Summarise this complaint: " + "the blender arrived broken and support never called back. " * 12 + str(i), 200))
    for i in range(40): jobs.append(("meera", "large", f"What is the return window for item {i % 5}?", 60))
    r.shuffle(jobs)
    for user, model, q, n in jobs:
        try: await gw.chat(user, model, [{"role": "user", "content": q}], n)
        except GatewayError: pass
asyncio.run(traffic())
with open("/tmp/gateway_log.jsonl", "w") as f:
    for e in gw.log: f.write(json.dumps(e) + "\n")
print("one line of the log:", open("/tmp/gateway_log.jsonl").readline().strip())

L = [json.loads(l) for l in open("/tmp/gateway_log.jsonl")]
by = defaultdict(lambda: dict(n=0, cost=0., pin=0, pout=0, ms=[], cached=0, fallback=0))
for e in L:
    for k in (("user", e["user"]), ("provider", e["provider"])):
        b = by[k]; b["n"] += 1; b["cost"] += e["cost"]; b["pin"] += e["input"]; b["pout"] += e["output"]; b["ms"].append(e["ms"]); b["cached"] += e["cached"]; b["fallback"] += e["fallback"]
total = sum(e["cost"] for e in L)
print(f"\n{'':16} | requests | ₹ spent | share | pieces in / out | slowest 5% | from cache | fell back")
for key in sorted(by, key=lambda k: (k[0], -by[k]["cost"])):
    b = by[key]; print(f"{key[0][:4]} {key[1]:11} | {b['n']:8} | ₹{b['cost']:6.3f} | {b['cost'] / total:4.0%}  | {b['pin']:6,} / {b['pout']:6,} | {np.percentile(b['ms'], 95):6.0f} ms  | {b['cached']:6}     | {b['fallback']:4}")
for p in (north, south):
    mine = [e for e in L if e["provider"] == p.name]; pin, pout = sum(e["input"] for e in mine), sum(e["output"] for e in mine)
    price = PRICES["north-large" if p.name == "north" else "south-small"]
    print(f"{p.name} bills {p.bill['input']:,} in, {p.bill['output']:,} out = ₹{(p.bill['input'] * price[0] + p.bill['output'] * price[1]) / 1e6:.3f}; "
          f"our log says {pin:,} / {pout:,}: {'the same' if (pin, pout) == (p.bill['input'], p.bill['output']) else 'DIFFERENT'}")
