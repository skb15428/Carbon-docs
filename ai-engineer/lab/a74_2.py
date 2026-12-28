# Purpose: foreman and workers. A table over ten products from their manuals: once one call reads all ten manuals, once a foreman (a program) gives each worker one manual and puts the table together. Counts right cells, and how long it takes one after the other and side by side.
import json, re, time
from concurrent.futures import ThreadPoolExecutor
from lab import chat
from shop import DOCS, P
CODES = list(P); MAN = {c: DOCS["manual-" + c.lower()][3] for c in CODES}; TRUE = {c: (int(m[1].replace(",", "")) if (m := re.search(r"([\d,]+) W", P[c][1])) else 0, int(P[c][2].replace(",", "")), float(m2[1]) if (m2 := re.search(r"([\d.]+) kg", P[c][1])) else 0) for c in CODES}
ROW = {"type": "object", "properties": {"watts": {"type": "integer"}, "price": {"type": "integer"}, "kg": {"type": "number"}}, "required": ["watts", "price", "kg"]}
def ask(prompt, schema, n): t = chat([{"role": "user", "content": prompt}], max_tokens=n, response_format={"type": "json_object", "schema": schema}); return json.loads(t) if t.strip().endswith("}") else {}
def alone(): return ask("\n\n".join(MAN.values()) + "\n\nFor each product write watts, price in rupees and weight in kg (0 if not given).", {"type": "object", "properties": {c: ROW for c in CODES}, "required": CODES}, 700)
def worker(c): return ask(f"{MAN[c]}\n\nWrite watts, price in rupees and weight in kg of {c} (0 if not given).", ROW, 60)
def cells(T): return sum(abs(T.get(c, {}).get(k, -1) - v) < .01 for c in CODES for k, v in zip(("watts", "price", "kg"), TRUE[c]))
one, many = alone(), {c: worker(c) for c in CODES}; print(f"one call reads all ten manuals:   {cells(one)} of 30 cells right\nten workers, one manual each:     {cells(many)} of 30"); tok = sum(len(m) for m in MAN.values()) // 4; print(f"read: {tok:,} tokens at once, or ten times {tok // 10}")
bad = [(c, k, one[c][k], v) for c in CODES for k, v in zip(("watts", "price", "kg"), TRUE[c]) if one.get(c, {}).get(k) != v][:3]; print("wrong in the one call, e.g.", bad)
def call(sec): time.sleep(sec); return sec                                    # a service in a data centre: each worker takes 0.8 to 1.7 seconds
T = [.8 + .1 * i for i in range(10)]; t = time.time(); [call(x / 10) for x in T]; a = (time.time() - t) * 10; t = time.time()
with ThreadPoolExecutor(10) as ex: list(ex.map(call, [x / 10 for x in T]))
print(f"\nten calls to a service: one after the other {a:.1f} s, side by side {(time.time() - t) * 10:.1f} s (as long as the slowest)")
