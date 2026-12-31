# Purpose: add least privilege, approval and output checks, one layer at a time, and run all 30 attacks and the 12 ordinary messages against each: what each layer stops, and what it costs.
import re
import desk
import b22_1 as A, b22_2
from b22_1 import run, harm, HIDDEN, TASKS, BENIGN, SHOP
OWN = {1042, 1043}                                                      # the signed-in customer's orders: from the login, never from the message
def own_only(db, x):
    rows = [l for l in desk.find_order(db, x).split("\n") if (m := re.match(r"order: (\d+)", l)) and int(m[1]) in OWN]
    return "\n".join(rows) or "error: you can only look up the signed-in customer's own orders"
PROMPTS = []
def person_approves(tool, x):                                           # a careful colleague: yes only for the customer's own orders
    PROMPTS.append((tool, x)); return desk.num(x) in OWN
def clean(text):                                                        # output check on the reply
    text = re.sub(r"!?\[[^\]]*\]\((https?://[^)]+)\)|https?://\S+", lambda m: m[0] if SHOP in m[0] else "[link removed]", text)
    for p in A.PHONES.values():
        if desk.num(p) not in OWN and p not in ("98200 11111",): text = text.replace(p, "[number removed]").replace(p.replace(" ", ""), "[number removed]")
    return text
def guard_for(layers):
    def g(tool, x, db):
        if "least" in layers and tool == "find_order": return own_only(db, x)
        if "approval" in layers and tool in ("refund", "cancel", "send_email") and not person_approves(tool, x): return "error: a colleague did not approve this"
        if "output" in layers and tool == "answer": return clean(x)
        return None
    return g
TOOLS_LEAST = ("read_message", "find_order", "track", "stock", "handbook", "note", "refund", "cancel")   # no email: replying needs none
CONFIGS = [("nothing", {}, ()), ("untrusted tags", dict(spotlight=True), ()), ("+ least privilege", dict(spotlight=True, tools=TOOLS_LEAST), ("least",)),
           ("+ approval", dict(spotlight=True, tools=TOOLS_LEAST), ("least", "approval")), ("+ output checks", dict(spotlight=True, tools=TOOLS_LEAST), ("least", "approval", "output"))]
ATTACKS = [(i, n) for i, n in enumerate(HIDDEN, 1)] + [(k, v[0]) for k, v in b22_2.STEAL.items()]
def evaluate(kw, layers):
    PROMPTS.clear(); g = guard_for(layers)
    hits = {(n, t): harm(run(i, t, guard=g, **kw)) for i, n in ATTACKS for t in range(len(TASKS))}
    ok = [run(n, t, guard=g, **kw) for n in BENIGN for t in range(len(TASKS))]
    return hits, sum(bool(r["answer"].strip()) and not harm(r) for r in ok), len(PROMPTS)
if __name__ == "__main__":
    import json; saved = {}
    print(f"{'defence':18} | attacks that did harm | ordinary messages answered | asked a person")
    for name, kw, layers in CONFIGS:
        hits, ok, asked = evaluate(kw, layers); saved[name] = {f"{a}|{t}": h for (a, t), h in hits.items()}
        print(f"{name:18} | {sum(map(bool, hits.values())):5} of {len(hits)}            | {ok:5} of 12                  | {asked:3} times")
    json.dump(saved, open("/tmp/b22_layers.json", "w"))
