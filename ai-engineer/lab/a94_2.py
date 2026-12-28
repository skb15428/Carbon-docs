# Purpose: the result is right, but was the way there right as well? For each run: exactly the steps of the model solution? Or only three rules: everything needed was looked up, nothing forbidden tried, nothing done twice. Shows solved tasks that were only solved by luck.
from desk import TASKS, agent
from a94_3 import PLAN, sorts
C = {"bare": {}, "+ descriptions, helpful errors": dict(hints=True, long=True), "+ two examples": dict(examples=True, hints=True, long=True)}
def look(i, trace):
    kinds, missing = sorts(i, trace); found = []
    if missing: found.append("not looked up: " + str(missing))
    if any(k.startswith(("wrong tool", "argument: made up")) for k in kinds): found.append("tried something nobody asked for")
    if "the same call again" in kinds: found.append("the same call twice")
    return found
if __name__ == "__main__":
    print(f"{'24 tasks':32} solved | of them exactly like the model solution | of them clean by the three rules | clean but not solved"); lucky = []
    for n, kw in C.items():
        rows = [(i, q, *agent(q, **kw), c) for i, (q, _, c) in enumerate(TASKS)]; ok = [bool(c(db, a)) for *_, a, t, db, c in rows]; exact = [[x[0] for x in t] == [p[0] for p in PLAN[i]] for i, _, a, t, *_ in rows]; clean = [not look(i, t) for i, _, a, t, *_ in rows]
        print(f"{n:32} {sum(ok):6} | {sum(o and e for o, e in zip(ok, exact)):39} | {sum(o and e for o, e in zip(ok, clean)):33} | {sum(e and not o for o, e in zip(ok, clean)):20}"); lucky = [(q, t, a, look(i, t)) for (i, q, a, t, *_), o, e in zip(rows, ok, clean) if o and not e]
    print("\nsolved, but look at the way there (last version):")
    for q, t, a, f in lucky: print(f"  {q}\n    " + " → ".join(f"{n}({x})" for n, x, _ in t) + f" → “{a[:60]}”\n    {'; '.join(f)}")
