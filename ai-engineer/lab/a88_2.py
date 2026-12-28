# Purpose: agents that go round in circles. The tiny agent may use up to 12 steps for each of 24 requests. How often does it do the very same thing twice, and what gets it out: nothing, a remark, taking the tool away, or stopping?
import json
from desk import RICH, TASKS, TOOLS, rules, schema, step, world, chat
def agent(task, way, limit=12):
    db = world(); m = [{"role": "system", "content": rules(tuple(TOOLS))}, {"role": "user", "content": task}]; done, same, calls, stuck = {}, 0, 0, 0
    for _ in range(limit):
        tools = tuple(t for t in TOOLS if not (way == "tool taken away" and stuck >= 1 and t == last)); a = step(m, tools); calls += 1; m.append({"role": "assistant", "content": json.dumps(a)})
        if a["tool"] == "answer": return a["input"], db, calls, same, "answered"
        last = a["tool"]; key = (a["tool"], a["input"].strip().lower()); out = done.get(key)
        if out is not None:                                                   # exactly this call has already happened
            same += 1; stuck += 1
            if way == "stop after 2 in a circle" and stuck >= 2: return "I'll pass this on to a colleague.", db, calls, same, "handed over"
            if way != "nothing": out = f"You have already done exactly this. The result was: {out}. Do something else, or use answer."
        else: stuck = 0
        if key not in done:
            try: out = TOOLS[a["tool"]][0](db, a["input"])
            except Exception as e: out = f"error: {e}"
            done[key] = out
        m.append({"role": "user", "content": f"Result of {a['tool']}: {out}"})
    return "", db, calls, same, "limit"
if __name__ == "__main__":
    print(f"{'24 requests, at most 12 steps':28} done | calls | the same again | ran into the limit | handed over")
    for way in ("nothing", "remark", "tool taken away", "stop after 2 in a circle"): R = [(agent(t, way), ok) for t, _, ok in TASKS]; print(f"{way:28} {sum(bool(ok(x[1], x[0])) for x, ok in R):4} | {sum(x[2] for x, _ in R):5} | {sum(x[3] for x, _ in R):14} | {sum(x[4] == 'limit' for x, _ in R):18} | {sum(x[4] == 'handed over' for x, _ in R):6}")
