# Purpose: real runs as tests. 24 runs are recorded: every decision of the model, every result of a tool. Then two kinds of replay. A: the program has changed, the model plays from the tape (milliseconds, free). B: the prompt has changed, the tools play from the tape. What does each of them notice?
import json, time
import desk
from desk import TASKS, TOOLS, world
TAPE = []
for t, _, good in TASKS: a, trace, db = desk.agent(t, examples=True, hints=True); TAPE.append({"task": t, "steps": [list(x) for x in trace], "answer": a, "right": bool(good(db, a))})
print(f"recorded: {len(TAPE)} runs, {sum(len(x['steps']) for x in TAPE)} tool calls, {len(json.dumps(TAPE)) // 1024} KB; right: {sum(x['right'] for x in TAPE)}")
def replay_program(tools):                                                    # A: same decisions, new program. What comes out differently?
    diff = []
    for x in TAPE:
        db = world()
        for tool, inp, out in x["steps"]:
            try: new = tools[tool](db, inp)
            except Exception as e: new = f"error: {e}"
            if new != out: diff.append((x["task"], tool, inp, out, new)); break
    return diff
desk.HINTS = True; now = {k: v[0] for k, v in TOOLS.items()}
def refund_careless(db, x): p = db.execute("select price from orders where id=?", (desk.num(x),)).fetchone(); db.execute("insert into refunds values(?,?)", (desk.num(x), p[0])); return f"{p[0]} rupees refunded for order {desk.num(x)}"
def order_new_date(db, x): return now["find_order"](db, x).replace("2026-", "26-")
def stock_wrong(db, x): return now["stock"](db, x).replace(": 0 in stock", ": sold out")
EDGE = [("refund", "1042"), ("refund", "9999"), ("cancel", "1043"), ("find_order", "")]; EDGE = [(t, x, now[t](world(), x)) for t, x in EDGE]      # written by hand: what hasn't happened yet, but mustn't go wrong
def attempt(f, x):
    try: return f(world(), x)
    except Exception as e: return f"crash: {type(e).__name__}"
def edge(tools): return [(t, x, out, new) for t, x, out in EDGE if (new := attempt(tools[t], x)) != out]
print("\nA: the program has changed"); t0 = time.time()
for name, change in (("nothing changed", {}), ("refund: check forgotten", {"refund": refund_careless}), ("find_order: date written differently", {"find_order": order_new_date}), ("stock: “sold out” instead of 0", {"stock": stock_wrong})):
    d, e = replay_program({**now, **change}), edge({**now, **change}); print(f"  {name:36} {len(d):2} of 24 runs, {len(e)} of 4 cases by hand differ" + (f"\n      {(d[0][1:] if d else e[0])[0]}({(d[0][1:] if d else e[0])[1]!r}): …{(d[0][1:] if d else e[0])[2][-44:]!r} → …{(d[0][1:] if d else e[0])[3][-44:]!r}" if d or e else ""))
print(f"  all four replays together: {(time.time() - t0) * 1000:.0f} ms, no model")
def replay_model(**kw):                                                       # B: new prompt; known calls are answered from the tape, unknown ones by the practice database
    same = other = broken = fixed = new = 0
    for x, (t, _, good) in zip(TAPE, TASKS):
        a, trace, db = desk.agent(t, **kw); ok = bool(good(db, a)); path = [s[:2] for s in map(list, trace)] == [s[:2] for s in x["steps"]]; known = {(s[0], s[1]) for s in x["steps"]}; new += sum((s[0], s[1]) not in known for s in trace); same += ok and x["right"] and path; other += ok and x["right"] and not path; broken += x["right"] and not ok; fixed += ok and not x["right"]
    return same, other, broken, fixed, new
print("\nB: the prompt has changed          right, same way | right, other way | broken now | fixed now | calls not on the tape")
for name, kw in (("nothing changed", dict(examples=True, hints=True)), ("examples taken out", dict(hints=True)), ("longer tool descriptions", dict(examples=True, hints=True, long=True))): s, o, b, f, n = replay_model(**kw); print(f"  {name:32} {s:15} | {o:16} | {b:10} | {f:9} | {n:6}")
