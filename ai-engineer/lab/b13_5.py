# Purpose: step 5: saving and resuming. The state is written after every step; the machine dies after a tool has run but before the state was saved. Without an idempotency key the customer gets the money twice.
import json, os
PAID = []
def pay(order, key=None, seen=set()):          # a payment service: with a key it remembers what it already did
    if key and key in seen: return f"already paid ({key})"
    seen.add(key) if key else None; PAID.append(order); return f"paid for order {order}"
def run(plan, f, crash_after=None, keys=False):
    s = json.load(open(f)) if os.path.exists(f) else {"step": 0, "done": []}
    while s["step"] < len(plan):
        order = plan[s["step"]]; out = pay(order, key=f"refund-{order}-{s['step']}" if keys else None)
        if crash_after == s["step"]: raise SystemExit("the machine dies before saving")
        s["done"].append(out); s["step"] += 1; json.dump(s, open(f + ".tmp", "w")); os.replace(f + ".tmp", f)          # write, then rename: never half a file
    return s
if __name__ == "__main__":
    for keys in (False, True):
        PAID.clear(); f = f"/tmp/state{keys}.json"; os.path.exists(f) and os.remove(f); pay.__defaults__[1].clear()
        try: run([1060, 1071], f, crash_after=1, keys=keys)
        except SystemExit as e: print(f"{'with keys' if keys else 'no keys':9}: {e}; saved: step {json.load(open(f))['step']}")
        s = run([1060, 1071], f, keys=keys); print(f"           resumed, finished at step {s['step']}; payments really made: {PAID}  ← order 1071 {'once' if PAID.count(1071) == 1 else 'TWICE'}")
