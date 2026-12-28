# Purpose: the heart of Terraform as an exercise. plan() compares what's written, what's remembered and what's really there; order() brings the steps into an order in which everything that's needed is there before; deleting goes the other way round.
def plan(want, state, real, new=frozenset({"region", "dimensions"})):          # want: {name: props}, state: {name: id}, real: {id: props}
    P = {}
    for k, w in want.items():
        r = real.get(state.get(k))
        if r is None: P[k] = "create"
        elif d := {x for x in set(w) | set(r) if w.get(x) != r.get(x)}: P[k] = "replace" if d & new else "change"
    P.update({k: "delete" for k in state if k not in want}); return P
def order(P, uses):          # uses: {name: set of the names it needs}
    out, open_ = [], {k for k, a in P.items() if a != "delete"}
    while open_:
        r = sorted(k for k in open_ if not (uses.get(k, set()) & open_))
        if not r: raise ValueError("circle: " + " ↔ ".join(sorted(open_)))
        out += [(P[k], k) for k in r]; open_ -= set(r)
    gone = {k for k, a in P.items() if a == "delete"}
    while gone: r = sorted(k for k in gone if not any(k in uses.get(o, set()) for o in gone)); out += [("delete", k) for k in r]; gone -= set(r)
    return out
if __name__ == "__main__":
    want = {"app": {"copies": 2}, "index": {"dimensions": 1024}, "bucket": {}}; uses = {"app": {"index"}, "index": {"bucket"}, "old-app": {"old-db"}}; P = plan(want, {}, {}); assert order(P, uses) == [("create", "bucket"), ("create", "index"), ("create", "app")]; print("first time:", " → ".join(k for _, k in order(P, uses)))
    st, real = {"app": 1, "index": 2, "bucket": 3}, {1: {"copies": 2}, 2: {"dimensions": 1024}, 3: {}}; assert plan(want, st, real) == {}; print("nothing changed: empty plan"); real[1] = {"copies": 9}; assert plan(want, st, real) == {"app": "change"}; del real[3]; assert plan(want, st, real)["bucket"] == "create"; print("changed or deleted by hand: noticed, though the memory says otherwise")
    assert plan({**want, "index": {"dimensions": 512}}, st, {1: {"copies": 2}, 2: {"dimensions": 1024}, 3: {}}) == {"index": "replace"}; print("size of the vectors: has to be made anew")
    d = order(plan({}, {"old-app": 8, "old-db": 9}, {8: {}, 9: {}}), uses); assert d == [("delete", "old-app"), ("delete", "old-db")]; print("deleting the other way round:", " → ".join(k for _, k in d))
    try: order({"a": "create", "b": "create"}, {"a": {"b"}, "b": {"a"}}); assert 0
    except ValueError as e: print("two that need each other:", e)
