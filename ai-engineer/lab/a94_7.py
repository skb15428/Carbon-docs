# Purpose: what does one solved task cost? Not per run but per success, with what the failures cost afterwards. Four ways to build the service desk: bare agent, better descriptions, plus examples, and the fixed path (workflow).
import json
from desk import KIND, TASKS, agent, step, workflow
IN, OUT, PERSON = 80 / 1e6, 400 / 1e6, 25          # rupees per token in and out; ₹25 when a person has to finish or repair a case
def measured(**kw):
    n = {"in": 0, "out": 0, "steps": 0}
    def brain(m, tools, think): a = step(m, tools, think); n["in"] += sum(len(x["content"]) for x in m) / 4; n["out"] += len(json.dumps(a)) / 4; n["steps"] += 1; return a          # about 4 characters per token
    ok = sum(bool(c(db, a)) for q, _, c in TASKS for a, _, db in [agent(q, brain=brain, **kw)]); return ok, n
def report(name, ok, n): run = (n["in"] * IN + n["out"] * OUT) / 24; print(f"{name:32} {ok:3} of 24 | {n['steps'] / 24:5.1f} | {n['in'] / 24:9,.0f} | ₹{run:.2f} | ₹{run * 24 / ok:11.2f} | ₹{run + PERSON * (24 - ok) / 24:.2f}")
if __name__ == "__main__":
    print(f"{'':32}   solved | steps | tokens in | a run | per success | per case, a person repairs the rest")
    for n, kw in {"bare agent": {}, "+ descriptions, helpful errors": dict(hints=True, long=True), "+ two examples": dict(examples=True, hints=True, long=True)}.items(): report(n, *measured(**kw))
    ok = sum(bool(c(db, a)) for q, _, c in TASKS for a, db in [workflow(q)]); report("fixed path, model only sorts", ok, {"steps": 24, "in": sum(len(q) + 60 + sum(len(k) + len(v) + 6 for k, v in KIND.items()) for q, *_ in TASKS) / 4, "out": 24 * 8})
    print("\na dearer model (10 times the price) that solves 22 of 24 with the same steps:"); ok, n = measured(examples=True, hints=True, long=True); run = (n["in"] * IN + n["out"] * OUT) / 24 * 10; print(f"  a run ₹{run:.2f}, per success ₹{run * 24 / 22:.2f}, per case with repairs ₹{run + PERSON * 2 / 24:.2f}")
