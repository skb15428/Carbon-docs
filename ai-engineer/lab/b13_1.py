# Purpose: step 1: the agent is a while loop. Ask the model, carry out the tool it names, show it the result, again, until it answers. Here with the shop's service desk (24 tasks with a check), first with a model played from a list, then with the small real one.
import json
import desk
from lab import chat
def loop(task, decide, tools, limit=6, db=None):
    db = db or desk.world(); m = [{"role": "system", "content": desk.rules(tools)}, {"role": "user", "content": task}]; steps = []
    while len(steps) < limit:
        a = decide(m, tools); m.append({"role": "assistant", "content": json.dumps(a)})
        if a["tool"] == "answer": return a["input"], steps, db
        out = desk.TOOLS[a["tool"]][0](db, a["input"]) if a["tool"] in desk.TOOLS else f"error: there is no tool {a['tool']}"
        steps.append((a["tool"], a["input"], out)); m.append({"role": "user", "content": f"Result of {a['tool']}: {out}"})
    return "", steps, db          # limit reached: no answer
BROKEN = []
def model(m, tools):          # the small model, its answer forced into the JSON shape
    t = chat(m, max_tokens=120, response_format=desk.schema(tools))
    try: return json.loads(t)
    except ValueError: BROKEN.append(t); return {"tool": "answer", "input": t[:80]}          # cut off at 120 pieces: half a JSON. The grammar can't prevent that
def played(*decisions): it = iter(decisions); return lambda m, tools: next(it)          # a model from a list: for testing the loop without any model
if __name__ == "__main__":
    a, s, db = loop("Cancel order 1060 and give me my money back.", played({"tool": "cancel", "input": "1060"}, {"tool": "refund", "input": "1060"}, {"tool": "answer", "input": "Done: cancelled and refunded."}), tuple(desk.TOOLS))
    print("played from a list:"); [print(f"   {t}({i!r}) → {o}") for t, i, o in s]; print(f"   answer: {a}  | task done: {bool(desk.TASKS[15][2](db, a))}")
    R = [(lambda a, s, db: (bool(c(db, a)), len(s)))(*loop(t, model, tuple(desk.TOOLS))) for t, n, c in desk.TASKS]; print(f"\nthe small real model, 24 tasks: {sum(r for r, _ in R)} done, on average {sum(n for _, n in R) / 24:.1f} tool calls; answers cut off in the middle of the JSON: {len(BROKEN)}")
