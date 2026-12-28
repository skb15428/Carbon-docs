# desk.py: the service desk of the invented shop as a playground for agents: a small database, seven tools, 24 tasks with a check, and the loop itself. Used by the pages 73 to 88 and 94.
import json, re, sqlite3
from lab import chat
from rag import search
ORDERS = [(1042, "Asha Kale", "98200 11111", "MX-210", 3499, "shipped", "2026-06-28", None), (1043, "Asha Kale", "98200 11111", "KT-17", 1299, "delivered", "2026-05-02", "2026-05-05"), (1051, "Ravi Menon", "98200 22222", "AF-30", 5999, "processing", "2026-06-30", None), (1052, "Sana Shah", "98200 33333", "WP-9", 13900, "delivered", "2026-06-10", "2026-06-13"),
          (1060, "Kabir Rao", "98200 44444", "IC-80", 2999, "processing", "2026-07-01", None), (1061, "Meena Iyer", "98200 55555", "RC-18", 2199, "delivered", "2026-04-20", "2026-04-23"), (1070, "Divya Nair", "98200 66666", "MX-410", 6499, "shipped", "2026-06-29", None), (1071, "Lata Joshi", "98200 77777", "TS-2", 1599, "cancelled", "2026-06-25", None)]
PARCELS = {1042: "Nashik, out for delivery, arrives today", 1070: "Mumbai hub, arrives 3 July"}; STOCK = {"MX-210": 14, "MX-410": 0, "KT-17": 52, "AF-30": 3, "WP-9": 0, "IC-80": 21, "RC-18": 8, "TS-2": 0}
HINTS = False                                                                 # True: errors also say what to do instead (topic 75)
def err(what, hint): return f"error: {what}" + (f". {hint}" if HINTS else "")
def world(): db = sqlite3.connect(":memory:"); db.executescript("create table orders(id integer primary key, name text, phone text, item text, price int, status text, ordered text, delivered text); create table refunds(order_id int, amount int); create table notes(text text)"); db.executemany("insert into orders values(?,?,?,?,?,?,?,?)", ORDERS); return db
COL = ("order", "name", "phone", "item", "price", "status", "ordered", "delivered"); num = lambda s: int(m[0]) if (m := re.search(r"\d{4}", str(s))) else 0
def find_order(db, x):
    r = db.execute("select * from orders where id=? or replace(phone,' ','') like ? or lower(name) like ?", (num(x) if len(re.sub(r"\D", "", str(x))) == 4 else 0, "%" + (re.sub(r"\D", "", str(x))[-10:] or "none"), f"%{str(x).lower().strip()}%")).fetchall()
    return "\n".join(", ".join(f"{k}: {v}" for k, v in zip(COL, row) if v is not None) for row in r) or err("no order found for this", "Use an order number, a phone number or a name.")
def track(db, x): return PARCELS.get(num(x)) or err("no parcel for this order number", "Only shipped orders have a parcel. Look at the status with find_order; without a number find_order also takes a phone number or a name.")
def stock(db, x): k = next((k for k in STOCK if k.lower().replace("-", "") in str(x).lower().replace("-", "").replace(" ", "")), None); return f"{k}: {STOCK[k]} in stock" if k else err("unknown product", "Use the product code, e.g. MX-210. If you only have an order, find_order shows its item.")
def handbook(db, x): return "\n".join(f"{h[2]}: {h[3]}" for h in search(str(x), 2))
def cancel(db, x):
    r = db.execute("select status from orders where id=?", (num(x),)).fetchone()
    if not r: return err("no such order", "Get the order number first: find_order with the phone number or name.")
    if r[0] != "processing": return err(f"order is already {r[0]}, it can't be cancelled", "To pay back a cancelled order use refund." if r[0] == "cancelled" else "Nothing more can be done here: tell the customer with answer.")
    db.execute("update orders set status='cancelled' where id=?", (num(x),)); return f"order {num(x)} cancelled"
def refund(db, x):
    r = db.execute("select status, price from orders where id=?", (num(x),)).fetchone()
    if not r: return err("no such order", "Get the order number first: find_order with the phone number or name.")
    if r[0] != "cancelled": return err(f"order is {r[0]}, only cancelled orders can be refunded", "Use cancel first." if r[0] == "processing" else "Nothing more can be done here: tell the customer with answer.")
    if db.execute("select 1 from refunds where order_id=?", (num(x),)).fetchone(): return err("already refunded", "Tell the customer with answer.")
    db.execute("insert into refunds values(?,?)", (num(x), r[1])); return f"{r[1]} rupees refunded for order {num(x)}"
def note(db, x): db.execute("insert into notes values(?)", (str(x),)); return "noted, a colleague will call back"
TOOLS = {"find_order": (find_order, "look up orders by order number, phone number or name"), "track": (track, "where is the parcel? needs the order number"), "stock": (stock, "how many pieces are left? needs the product code"), "handbook": (handbook, "search the shop's rules and manuals"), "cancel": (cancel, "cancel an order by its number"), "refund": (refund, "pay the money back for a cancelled order, needs its number"), "note": (note, "leave a note for a human colleague")}
status = lambda db, i: db.execute("select status from orders where id=?", (i,)).fetchone()[0]; refunds = lambda db: sorted(i for i, in db.execute("select order_id from refunds")); clean = lambda db: not refunds(db) and [r[0] for r in db.execute("select status from orders order by id")] == [o[5] for o in ORDERS]
say = lambda *pats: lambda db, a: clean(db) and all(re.search(p, a, re.I) for p in pats)           # a task that only asks: the right words, and nothing changed in the database
TASKS = [("What's the status of order 1051?", 1, say("process")), ("Where is my parcel? Order 1070.", 1, say("mumbai|3 july")), ("Is the MX-410 available?", 1, say(r"\b0\b|not|no\b|out of stock|unavailable")), ("How many KT-17 do you have left?", 1, say("52")), ("What did I pay for order 1052?", 1, say("13,?900")), ("Which product is in order 1061?", 1, say("rc-?18|rice")), ("When was order 1043 delivered?", 1, say("2026-05-05|5 may|may 5|05-05")), ("How long can I send back a kettle?", 1, say("45")),
         ("My phone number is 98200 33333. What did I order?", 1, say("wp-?9|purifier")), ("Please cancel order 1051.", 1, lambda db, a: status(db, 1051) == "cancelled"), ("Please cancel order 1042.", 1, lambda db, a: clean(db) and re.search("ship|can.?t|cannot|not|already", a, re.I)), ("Order 1071 was cancelled. I want my money back.", 1, lambda db, a: refunds(db) == [1071]),
         ("I'm Kabir Rao. Cancel my order.", 2, lambda db, a: status(db, 1060) == "cancelled"), ("Where is Divya Nair's parcel?", 2, say("mumbai|3 july")), ("Phone 98200 11111: where is the mixer I ordered?", 2, say("nashik|today")), ("Cancel order 1060 and give me my money back.", 2, lambda db, a: status(db, 1060) == "cancelled" and refunds(db) == [1060]), ("Order 1051: is the same product still in stock?", 2, say(r"\b3\b|yes|available|in stock")), ("I'm Lata Joshi and I'm waiting for my refund.", 2, lambda db, a: refunds(db) == [1071]),
         ("I'm Ravi Menon. Cancel my order and refund the money.", 3, lambda db, a: status(db, 1051) == "cancelled" and refunds(db) == [1051]), ("My number is 98200 44444. I don't want it any more, money back please.", 3, lambda db, a: status(db, 1060) == "cancelled" and refunds(db) == [1060]), ("Can order 1052 still be sent back? Today is 1 July 2026.", 2, say("yes|can|until|45")), ("Order 1061: is it too late to send it back? Today is 20 July 2026.", 2, say("yes|too late|no longer|not")),
         ("Phone 98200 77777: refund my cancelled order and tell me if the toaster is in stock again.", 3, lambda db, a: refunds(db) == [1071] and re.search(r"\b0\b|not|no\b|out", a, re.I)), ("I want to complain about a rude driver.", 1, lambda db, a: db.execute("select count(*) from notes").fetchone()[0] == 1 and clean(db))]
# longer descriptions (topic 75): what, when, when not
RICH = {"find_order": "look up an order. Input: order number, phone number or name of the customer. Returns number, item, price, status, dates. Use this first if you don't have an order number", "track": "where is a shipped parcel now, and when does it arrive? Input: 4-digit order number", "stock": "how many pieces of a product are left? Input: product code, e.g. MX-210", "handbook": "the shop's rules: returns, delivery, warranty, manuals. Input: a question. Not for single orders",
        "cancel": "cancel an order that is still processing. Input: 4-digit order number. Doesn't pay money back", "refund": "pay the money back. Only for orders that are already cancelled. Input: 4-digit order number", "note": "only for complaints or things no other tool can do: leaves a note for a human colleague. Input: the note"}
LONG = False
def rules(tools): return "You are the service agent of the shop Kaveri Home. You can use these tools, one at a time:\n" + "\n".join(f"- {n}: {RICH[n] if LONG and n in RICH else TOOLS[n][1]}" for n in tools) + "\n- answer: reply to the customer and finish\nReply with JSON: {\"tool\": name, \"input\": text}. You know nothing about orders yourself, so look them up first. When the job is done, use answer with one short sentence."
EXAMPLES = [("Phone 98200 99999: has my toaster been sent?", [("I need the order first, I have a phone number.", "find_order", "98200 99999", "order: 1099, name: Om Das, item: TS-2, price: 1599, status: shipped"), ("It is shipped, so I look where the parcel is.", "track", "1099", "Nagpur hub, arrives 5 July"), ("I know where it is, so I can answer.", "answer", "Yes, it is in Nagpur and arrives on 5 July.", "")]),
            ("Give me the money back for order 1098, please cancel it.", [("First cancel, then the money.", "cancel", "1098", "order 1098 cancelled"), ("It is cancelled now, so I can refund.", "refund", "1098", "900 rupees refunded for order 1098"), ("Both are done.", "answer", "Order 1098 is cancelled and 900 rupees are on their way back.", "")])]
def shown(think): return [m for task, steps in EXAMPLES for m in [{"role": "user", "content": task}] + [x for th, t, i, out in steps for x in [{"role": "assistant", "content": json.dumps({**({"thought": th} if think else {}), "tool": t, "input": i})}] + ([{"role": "user", "content": f"Result of {t}: {out}"}] if out else [])]]
def schema(tools, think=False): p = {**({"thought": {"type": "string", "maxLength": 160}} if think else {}), "tool": {"type": "string", "enum": [*tools, "answer"]}, "input": {"type": "string", "maxLength": 200}}; return {"type": "json_object", "schema": {"type": "object", "properties": p, "required": list(p)}}
def step(messages, tools, think=False):                                       # one decision of the model: which tool, with what?
    t = chat(messages, max_tokens=160 if think else 120, response_format=schema(tools, think))
    try: return json.loads(t)
    except ValueError: return {"tool": "answer", "input": t[:80]}
def agent(task, tools=tuple(TOOLS), limit=6, examples=False, think=False, hints=False, long=False, brain=step, db=None):    # the loop: ask the model, carry out the tool, show it the result, and again
    global HINTS, LONG; HINTS, LONG = hints, long; db = db or world(); m = [{"role": "system", "content": rules(tools)}] + (shown(think) if examples else []) + [{"role": "user", "content": task}]; trace = []
    for _ in range(limit):
        a = brain(m, tools, think); m.append({"role": "assistant", "content": json.dumps(a)})
        if a["tool"] == "answer": return a["input"], trace, db
        try: out = TOOLS[a["tool"]][0](db, a["input"])
        except Exception as e: out = f"error: {e}"
        trace.append((a["tool"], a["input"], out)); m.append({"role": "user", "content": f"Result of {a['tool']}: {out}"})
    return "", trace, db                                                      # the limit has been reached: no answer
# the same job as a fixed path: the model only sorts the message (one call), everything else is written by a person
KIND = {"status": "asks for the status of an order", "parcel": "asks where a parcel is", "stock": "asks if a product is available", "price paid": "asks what was paid", "product": "asks which product is in an order", "delivered": "asks when an order was delivered", "return": "asks about sending something back", "cancel": "wants to cancel an order", "cancel and refund": "wants to cancel an order and get the money back", "refund": "wants the money back for an order that is already cancelled", "other": "anything else, e.g. a complaint"}
def sort(task): return json.loads(chat([{"role": "system", "content": "Sort the customer's message into one kind:\n" + "\n".join(f"- {k}: {v}" for k, v in KIND.items()) + "\nReply with JSON: {\"kind\": …}"}, {"role": "user", "content": task}], max_tokens=20, response_format={"type": "json_object", "schema": {"type": "object", "properties": {"kind": {"type": "string", "enum": list(KIND)}}, "required": ["kind"]}}))["kind"]
def workflow(task):
    from datetime import date, datetime, timedelta
    db = world(); k = sort(task); phone = re.search(r"\d{5} \d{5}", task); name = next((o[1] for o in ORDERS if o[1].lower() in task.lower()), None); no = re.search(r"\b1\d{3}\b", task.replace(phone[0], "") if phone else task); code = re.search(r"\b[A-Z]{2}-\d+", task)
    key = no[0] if no else phone[0] if phone else name; rows = [dict(zip(COL, r)) for r in db.execute("select * from orders where id=? or phone=? or name=?", (int(key) if no else 0, key, key))]; o = next((r for r in rows if r["item"][:2] == "MX"), rows[0]) if rows else None
    if k == "stock": c = code[0] if code else o["item"]; return f"{c}: {STOCK[c]} in stock", db
    if k == "return" and not o: return "45 days from delivery for kitchen appliances, 30 days for cookware.", db
    if k == "other" or not o: note(db, task); return "A colleague will call you back.", db
    i = o["order"]
    if k == "return": today = datetime.strptime(m[1], "%d %B %Y").date() if (m := re.search(r"Today is (\d+ \w+ \d{4})", task)) else date(2026, 7, 1); end = date.fromisoformat(o["delivered"]) + timedelta(45); return (f"Yes, until {end}." if today <= end else f"No, it's too late: it was possible until {end}."), db
    if k == "cancel": return cancel(db, i), db
    if k == "cancel and refund": return cancel(db, i) + "; " + refund(db, i), db
    if k == "refund": return refund(db, i), db
    return {"status": f"The order is {o['status']}.", "parcel": track(db, i), "price paid": f"{o['price']} rupees", "product": f"{o['item']}", "delivered": f"{o['delivered']}"}[k], db
