# Purpose: a cache for answers as an exercise: tidy up, a key with everything the answer depends on, deadlines per kind, throwing out by document, no caching of mistakes, and if 50 people ask the same thing at the same moment, only one goes to the model.
import hashlib, json, re, threading, time
class AnswerCache:
    TTL = dict(rules=7 * 86400, prices=3600, stock=0)
    def __init__(s, model, clock=time.time): s.model, s.clock, s.d, s.by, s.lock, s.run = model, clock, {}, {}, threading.Lock(), {}
    @staticmethod
    def tidy(q): return re.sub(r"\s+", " ", re.sub(r"[?!.,]+(?=\s|$)", "", q.lower())).strip()
    def key(s, q, user, groups, version): t = s.tidy(q); mine = re.search(r"\b(my|mine|i|me)\b", t); return hashlib.sha256(json.dumps([t, user if mine else None, sorted(groups), version]).encode()).hexdigest()
    def ask(s, q, user, groups=("all",), version="p1/m1"):
        k = s.key(q, user, groups, version)
        with s.lock:
            e = s.d.get(k)
            if e and e["until"] > s.clock(): return e["text"], "cache"
            r = s.run.get(k); first = r is None
            if first: r = s.run[k] = dict(done=threading.Event(), out=None)
        if not first: r["done"].wait(30); return r["out"][0], "waited"          # somebody's already asking: wait for his answer
        try:
            text, kind, docs, ok = s.model(q, user); r["out"] = (text,)
            if ok and s.TTL.get(kind, 0):
                with s.lock: s.d[k] = dict(text=text, until=s.clock() + s.TTL[kind]); [s.by.setdefault(d, set()).add(k) for d in docs]
            return text, "model"
        finally:
            r["out"] = r["out"] or ("Something went wrong, please try again.",); r["done"].set(); s.run.pop(k, None)
    def changed(s, doc):
        with s.lock: return sum(s.d.pop(k, None) is not None for k in s.by.pop(doc, ()))
if __name__ == "__main__":
    calls, now, mode = [], [0.], ["ok"]
    def model(q, user):
        calls.append(q); time.sleep(.05)
        if mode[0] == "bad": return "Sorry, overloaded", "rules", [], False
        if "order" in q.lower(): return f"order of {user}", "rules", [], True
        return ("In stock: 3", "stock", ["stock"], True) if "stock" in q.lower() else ("1,499 rupees", "prices", ["prices.md"], True) if "cost" in q.lower() else ("45 days", "rules", ["returns.md"], True)
    C = AnswerCache(model, lambda: now[0]); a = C.ask("How long can I send back a kettle?", "asha"); assert C.ask("what does the kettle cost", "asha")[1] == "model" and C.ask("What does the kettle  cost?", "ravi") == ("1,499 rupees", "cache"); print("typed differently, the same answer: from the cache")
    assert C.ask("Where is my order?", "asha")[0] != C.ask("where is my order", "ravi")[0]; assert C.ask("what does the kettle cost", "mira", ("all", "staff"))[1] == "model"; print("personal and with other permissions: never somebody else's")
    now[0] = 3700; assert C.ask("what does the kettle cost", "asha")[1] == "model"; assert C.changed("prices.md") >= 1 and C.ask("what does the kettle cost", "asha")[1] == "model"; print("too old, or the document's changed: asked again")
    assert C.ask("in stock?", "a")[1] == C.ask("in stock?", "a")[1] == "model"; mode[0] = "bad"; assert C.ask("is it washable", "a")[0].startswith("Sorry"); mode[0] = "ok"; assert C.ask("is it washable", "a") == ("45 days", "model"); print("stock and mistakes: never kept")
    n = len(calls); out = []; T = [threading.Thread(target=lambda: out.append(C.ask("is the lid included", "x"))) for _ in range(50)]; [t.start() for t in T]; [t.join() for t in T]; assert len(calls) == n + 1 and len({o[0] for o in out}) == 1; print("50 people at the same moment: one call to the model")
