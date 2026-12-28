# Purpose: one call after the other, many at once, or a small program that calls the tools? "Which of our 40 open orders are late, and how much money is in them?" Counts what the model has to read and write in each case, and how long it takes.
import json, random
r = random.Random(0); IDS = list(range(1001, 1041)); DB = {i: {"order": i, "customer": f"C{r.randint(100, 999)}", "item": r.choice(["MX-210", "KT-17", "AF-30"]), "price": r.randint(9, 70) * 100 - 1, "status": r.choice(["shipped", "processing"]), "promised": f"2026-07-{r.randint(1, 28):02}", "address": "Baner Road 12, Pune 411045", "phone": "98200 11111", "notes": "leave with the neighbour if nobody is at home"} for i in IDS}; TODAY = "2026-07-10"
def get_order(i): return DB[i]
tok = lambda x: len(x if isinstance(x, str) else json.dumps(x)) // 4; START, CALL = 1500, 25; SEC = 1.5                                              # rules and tools; one call written; seconds per round of the model
results = [tok(get_order(i)) for i in IDS]; answer = 60
one = sum(START + sum(CALL + x for x in results[:k]) for k in range(41)); w1 = 40 * CALL + answer
par = START + (START + sum(CALL + x for x in results)); w2 = 40 * CALL + answer
CODE = """late = [o for o in map(get_order, ids) if o["promised"] < "2026-07-10"]
print(len(late), sum(o["price"] for o in late), [o["order"] for o in late][:10])"""
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()) as out: exec(CODE, {"get_order": get_order, "ids": IDS})                                              # in real life in a sandbox (topic 85)
prog = START + (START + tok(CODE) + tok(out.getvalue())); w3 = tok(CODE) + answer; late = [o for o in DB.values() if o["promised"] < TODAY]
print(f"{'':28} | model reads | writes | rounds | seconds |    ₹"); [print(f"{n:28} | {a:11,} | {b:6,} | {c:6} | {c * SEC + d:7.1f} | {a * 80e-6 + b * 400e-6:5.2f}") for n, a, b, c, d in (("40 calls, one after the other", one, w1, 41, 40 * .1), ("40 calls at once", par, w2, 2, .3), ("a small program calls them", prog, w3, 2, 1.0))]
print(f"\nthe program:\n{CODE}\nits output, all that the model gets to see: {out.getvalue().strip()}"); print(f"checked: {len(late)} late, {sum(o['price'] for o in late):,} rupees")
