# Purpose: solution to the exercise: the connector. Alarms arrive one after the other, also late ones; it puts them together into cases if they share a person, a computer or a program within 24 hours. What very many people touch doesn't connect anybody, and two cases that turn out to be one are merged.
from collections import defaultdict
class Connector:
    def __init__(s, hours=24, busy=5): s.w, s.busy, s.case, s.open, s.who, s.n = hours * 3600, busy, {}, defaultdict(list), defaultdict(set), 0          # open: thing → [(case, time)]
    def _root(s, c):
        while s.case[c].get("into") is not None: c = s.case[c]["into"]
        return c
    def add(s, t, person, kind, things, bits):          # → the case it belongs to
        keys = [("person", person)] + [tuple(x) for x in things]; [s.who[x].add(person) for x in keys]; hit = {s._root(c) for x in keys if x[0] == "person" or len(s.who[x]) <= s.busy for c, u in s.open[x] if abs(t - u) <= s.w}
        if hit: c = min(hit); [s._merge(o, c) for o in hit - {c}]
        else: s.n += 1; c = s.n; s.case[c] = dict(kinds={}, people=set(), first=t, last=t, alarms=0, into=None)
        d = s.case[c]; d["kinds"][kind] = max(d["kinds"].get(kind, 0), bits); d["people"].add(person); d["first"], d["last"], d["alarms"] = min(d["first"], t), max(d["last"], t), d["alarms"] + 1
        for x in keys: s.open[x] = [(q, u) for q, u in s.open[x] if u > t - 3 * s.w] + [(c, t)]
        return c
    def _merge(s, a, b): x, y = s.case[a], s.case[b]; [y["kinds"].__setitem__(k, max(v, y["kinds"].get(k, 0))) for k, v in x["kinds"].items()]; y["people"] |= x["people"]; y["first"], y["last"], y["alarms"] = min(x["first"], y["first"]), max(x["last"], y["last"]), x["alarms"] + y["alarms"]; x["into"] = b
    def points(s, c): d = s.case[s._root(c)]; return sum(d["kinds"].values()) + 2.5 * (len(d["kinds"]) - 1)
    def top(s, n=3): return sorted((c for c in s.case if s.case[c]["into"] is None), key=lambda c: -s.points(c))[:n]
if __name__ == "__main__":
    h = 3600; C = Connector(); a = C.add(0, "asha", "login", [("place", "far away")], 8); b = C.add(2 * h, "asha", "program", [("program", "x9")], 9); assert a == b; r = C.add(3 * h, "ravi", "files", [("server", "S7")], 7); assert r != a; j = C.add(5 * h, "asha", "other PC", [("person", "ravi")], 6); assert C._root(r) == C._root(a) == j; assert C.case[j]["people"] == {"asha", "ravi"} and C.case[j]["alarms"] == 4 and len(C.case[j]["kinds"]) == 4; print("asha → ravi: one case,", C.case[j]["kinds"], f"{C.points(j)} points")
    late = C.add(1 * h, "ravi", "mail", [], 3); assert C._root(late) == j and C.case[j]["first"] == 0; new = C.add(60 * h, "asha", "login", [("place", "far away")], 8); assert C._root(new) != j; print("a late one's put in, two days later a new case begins")
    D = Connector(busy=5); L = [D.add(i * 60, f"p{i}", "program", [("program", "update 12")], 6) for i in range(200)]; n = len({D._root(c) for c in L}); print(f"an update on 200 computers: {n} cases instead of one ball of wool"); assert n >= 195 and C.top(1) == [j]; print("everything right")
