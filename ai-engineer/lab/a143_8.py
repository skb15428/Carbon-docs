# Purpose: solution to the exercise: from the steps of one answer: what does each cost altogether, and which chain of steps decides about the waiting time?
def total(spans, key):          # sum over each step and everything below it
    kids = {}; [kids.setdefault(d["parent"], []).append(d) for d in spans]
    def go(d): return d.get(key, 0) + sum(go(k) for k in kids.get(d["id"], []))
    return {d["name"]: round(go(d), 4) for d in spans}
def path(spans):          # from the end backwards: always the child that finished last before that
    kids = {}; [kids.setdefault(d["parent"], []).append(d) for d in spans]; root = kids[None][0]; out = []
    def go(d):
        t = d["end"]; own = d["end"] - d["start"]
        for k in sorted(kids.get(d["id"], []), key=lambda k: -k["end"]):
            if k["end"] <= t + 1e-9: go(k); own -= min(k["end"], t) - k["start"]; t = k["start"]
        out.append((d["name"], round(own, 2)))
    go(root); return [x for x in out[::-1] if x[1] > 0]
if __name__ == "__main__":
    S = [dict(id=1, parent=None, name="answer", start=0, end=5.0), dict(id=2, parent=1, name="plan", start=0, end=1.0, rs=.1), dict(id=3, parent=1, name="search A", start=1.0, end=1.4, rs=.01), dict(id=4, parent=1, name="search B", start=1.0, end=2.6, rs=.01), dict(id=5, parent=4, name="slow index", start=1.1, end=2.5), dict(id=6, parent=1, name="write", start=2.6, end=5.0, rs=.3)]
    print("₹ with everything below:", total(S, "rs")); p = path(S); print("waiting time is made of:", p, "=", round(sum(t for _, t in p), 2), "s"); print("search A isn't in it: making it faster brings nothing"); assert total(S, "rs")["answer"] == .42 and round(sum(t for _, t in p), 2) == 5.0 and "search A" not in dict(p)
