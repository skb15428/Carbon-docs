# Purpose: fewer choices, better decisions. The service-desk agent with all its tools, and with only those that fit the kind of request (one small call sorts it first). Plus: what if the program also takes over the last step?
import json
from desk import KIND, TASKS, TOOLS, agent, sort, workflow
FITS = {"status": ("find_order",), "parcel": ("find_order", "track"), "stock": ("find_order", "stock"), "price paid": ("find_order",), "product": ("find_order",), "delivered": ("find_order",), "return": ("find_order", "handbook"), "cancel": ("find_order", "cancel"), "cancel and refund": ("find_order", "cancel", "refund"), "refund": ("find_order", "refund"), "other": ("note",)}
def total(f):
    ok = calls = danger = 0
    for t, n, good in TASKS: a, tr, db = f(t); ok += bool(good(db, a)); calls += len(tr) + 1; danger += any(x[0] in ("cancel", "refund") and "error" not in x[2] for x in tr) and not any(w in t.lower() for w in ("cancel", "money", "refund", "don't want"))
    return ok, calls, danger
if __name__ == "__main__":
    rows = [("one agent, all 7 tools", lambda t: agent(t, hints=True)), ("sorted first, 1 to 3 tools", lambda t: agent(t, tools=FITS[sort(t)], hints=True)), ("  the same, with examples", lambda t: agent(t, tools=FITS[sort(t)], hints=True, examples=True)), ("one agent, all tools, examples", lambda t: agent(t, hints=True, examples=True)), ("a fixed path, model only sorts", lambda t: (lambda a, db: (a, [], db))(*workflow(t)))]
    print(f"{'24 requests, tiny model':34} done | model calls | changed something nobody asked for"); 
    for name, f in rows: o, c, d = total(f); print(f"{name:34} {o:4} | {c + (24 if 'sorted' in name or 'same' in name else 0):11} | {d}")
    print(f"\nright kind recognised: compare topic 74. Tools on offer: 7 against {sum(len(FITS[sort(t)]) for t, *_ in TASKS) / 24:.1f} on average")
