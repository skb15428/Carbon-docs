# Purpose: LangGraph in 25 lines, to understand it: nodes, edges, reducers, saved states, pausing for a person, and going on after a crash. Nothing here is magic.
import json, sqlite3
class Pause(Exception): pass
class Mini:
    def __init__(self, nodes, edges, reducers={}, db=":memory:"): self.nodes, self.edges, self.red = nodes, edges, reducers; self.db = sqlite3.connect(db); self.db.execute("create table if not exists saved(thread text, step int, next text, state text, primary key(thread, step))")
    def last(self, th): r = self.db.execute("select step, next, state from saved where thread=? order by step desc limit 1", (th,)).fetchone(); return (r[0], r[1], json.loads(r[2])) if r else (0, None, {})
    def save(self, th, step, nxt, state): self.db.execute("insert or replace into saved values(?,?,?,?)", (th, step, nxt, json.dumps(state))); self.db.commit()
    def merge(self, state, new): return {**state, **{k: self.red[k](state.get(k, []), v) if k in self.red else v for k, v in new.items()}}                                          # reducer or replace
    def run(self, th, given=None, answer=None, limit=25):
        step, node, state = self.last(th)
        if node is None: node, state = "start", given or {}; self.save(th, 0, node, state)
        while node != "end" and step < limit:
            def ask(q, box=[answer]):                                        # the node calls ask(…): without an answer it stops here
                if box[0] is None: raise Pause(q)
                a, box[0] = box[0], None; return a
            try: new = self.nodes[node](state, ask)
            except Pause as p: return {"paused at": node, "question": str(p)}
            answer = None; state = self.merge(state, new or {}); e = self.edges[node]; node = e(state) if callable(e) else e; step += 1; self.save(th, step, node, state)                  # first save, then the next node
        return state
crash = [True]
def look(s, ask): return {"amount": 1599, "log": ["look"]}
def approve(s, ask): return {"ok": ask(f"Pay back {s['amount']} rupees?") == "yes", "log": ["approve"]}
def pay(s, ask):
    if crash[0]: crash[0] = False; raise RuntimeError("power cut")
    return {"result": "paid", "log": ["pay"]}
g = Mini({"start": look, "approve": approve, "pay": pay}, {"start": "approve", "approve": lambda s: "pay" if s["ok"] else "end", "pay": "end"}, {"log": lambda a, b: a + b})
print("1", g.run("case-1", {"order": 1071}))
try: g.run("case-1", answer="yes")
except RuntimeError as e: print("2 crash in the middle:", e, "| saved: step", g.last("case-1")[0], "next", g.last("case-1")[1])
print("3", g.run("case-1")); print("4 another case, answer no:", g.run("case-2", {"order": 1071}) and g.run("case-2", answer="no")); print("5 history:", [(s, n) for s, n in g.db.execute("select step, next from saved where thread='case-1' order by step")])
