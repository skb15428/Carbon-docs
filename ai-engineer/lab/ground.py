# ground.py: Terraform in miniature, to see how it thinks. A pretend cloud, a plan (what's missing, what's different, what's too much), apply in the right order, and a state file as memory. Used by page 126.
import copy, json
class Cloud:          # a pretend cloud: things with properties, and a diary of what has happened
    def __init__(s, limits=None): s.things, s.n, s.log, s.limits, s.clock = {}, 0, [], limits or {}, 0.
    def create(s, kind, props):
        if kind == "model_endpoint" and sum(t["props"].get("gpus", 0) for t in s.things.values()) + props.get("gpus", 0) > s.limits.get("gpus", 10 ** 9): raise RuntimeError(f"quota: only {s.limits['gpus']} GPUs allowed")
        s.n += 1; i = f"{kind}-{s.n}"; s.things[i] = dict(kind=kind, props=copy.deepcopy(props), data=0); s.clock += {"model_endpoint": 8., "search_index": 4.}.get(kind, .5); s.log.append(("+", i)); return i
    def change(s, i, props): s.things[i]["props"] = copy.deepcopy(props); s.clock += .5; s.log.append(("~", i))
    def delete(s, i): s.things.pop(i); s.clock += .5; s.log.append(("-", i))
NEW = {"model_endpoint": {"region"}, "search_index": {"dimensions", "region"}, "database": {"region"}}          # whoever changes these has to have the thing made anew: they can't be changed in place
def needs(props): return {v[1:].split(".")[0] + "." + v[1:].split(".")[1] for v in props.values() if isinstance(v, str) and v.startswith("@")}          # "@search_index.docs" means: the address of that thing
def plan(want, state, cloud):          # want: {"kind.name": properties}; state: {"kind.name": {"id", "props"}}; looks at the real cloud too (drift)
    P = []
    for k, w in want.items():
        s = state.get(k); real = cloud.things.get(s["id"]) if s else None; prot = w.get("keep")
        if not s or not real: P.append(("+", k, "" if not s else "was deleted by hand")); continue
        d = {x: (real["props"].get(x), w.get(x)) for x in set(real["props"]) | set(w) if real["props"].get(x) != w.get(x) and x not in ("keep",)}
        if d: new = bool(set(d) & NEW.get(k.split(".")[0], set())); P.append(("-/+" if new else "~", k, ", ".join(f"{x}: {a} → {b}" for x, (a, b) in sorted(d.items())) + (" (KEPT: refused)" if new and prot else "")))
    P += [("-", k, "KEPT: refused" if s["props"].get("keep") else "") for k, s in state.items() if k not in want]; return P
def apply(want, state, cloud):
    P = plan(want, state, cloud)
    if any("KEPT" in w for _, _, w in P): raise RuntimeError("protected: " + next(k for _, k, w in P if "KEPT" in w))
    todo = {k: a for a, k, _ in P if a != "-"}; done = set(want) - set(todo)
    while todo:
        ready = [k for k in todo if needs(want[k]) <= done] or [next(iter(todo))]          # first what the others need
        for k in ready:
            a = todo.pop(k); w = want[k]
            if a == "~": cloud.change(state[k]["id"], w); state[k]["props"] = copy.deepcopy(w)
            else:
                if a == "-/+": cloud.delete(state[k]["id"])
                state[k] = dict(id=cloud.create(k.split(".")[0], w), props=copy.deepcopy(w))
            done.add(k)
    for a, k, _ in P:
        if a == "-": i = state.pop(k)["id"]; i in cloud.things and cloud.delete(i)
    return P
def show(P): return "no changes: everything's as it's written" if not P else "\n".join(f"  {a:3} {k:24} {w}" for a, k, w in P)
