# Purpose: the same 24 requests to a service desk, done by an agent and by a fixed path. The tiny model decides every step itself, or it only sorts the message and a program does the rest. Counts what gets done, in how many model calls, and by how many steps a request needs.
from desk import TASKS, agent, workflow
def report(name, runs, calls): by = [f"{sum(ok for ok, (_, n, _) in zip(runs, TASKS) if n == k)}/{sum(n == k for _, n, _ in TASKS)}" for k in (1, 2, 3)]; print(f"{name:42} {sum(runs):4} of 24 | 1 step {by[0]:>5}, 2 steps {by[1]:>4}, 3 steps {by[2]} | {calls / 24:.1f}")
print(f"{'':42} {'done':10} | needs …                               | model calls")
for name, kw in (("agent, only told the tools", {}), ("+ says a thought first (ReAct)", {"think": True}), ("+ two examples", {"examples": True}), ("+ two examples, errors that help", {"examples": True, "hints": True})):
    R = [agent(t, **kw) for t, _, _ in TASKS]; report(name, [bool(c(db, a)) for (a, _, db), (_, _, c) in zip(R, TASKS)], sum(len(tr) + (a != "") for a, tr, _ in R))
W = [workflow(t) for t, _, _ in TASKS]; report("fixed path: model sorts, program does", [bool(c(db, a)) for (a, db), (_, _, c) in zip(W, TASKS)], 24)
a, tr, _ = agent("Where is Divya Nair's parcel?", examples=True); print("\none run, step by step: Where is Divya Nair's parcel?"); [print(f"  {t}({i}) → {o[:88]}") for t, i, o in tr]; print("  answer:", a)
