# Purpose: solution to the exercise: the loop with a budget in rupees and loop detection. When either stops it, the customer gets what's been done so far instead of silence. Tested with models played from a list.
import json
def run(task, decide, tools, max_steps=8, max_rupees=.05, price=80e-6, count=lambda m: sum(len(x["content"]) // 4 for x in m)):
    m = [{"role": "user", "content": task}]; done, spent, last = [], 0., []
    for _ in range(max_steps):
        cost = count(m) * price
        if spent + cost > max_rupees: return f"I stopped to stay within the budget. Done so far: {'; '.join(done) or 'nothing'}.", spent
        spent += cost; c = decide(m); key = json.dumps(c, sort_keys=True); last = (last + [key])[-3:]
        if c["tool"] == "answer": return c["text"], spent
        if len(last) == 3 and len(set(last)) == 1: return f"I seem to be going round in circles, so a colleague will look at it. Done so far: {'; '.join(done) or 'nothing'}.", spent
        out = tools[c["tool"]](c.get("arg")); done.append(f"{c['tool']}: {out}"); m += [{"role": "assistant", "content": key}, {"role": "user", "content": out}]
    return f"I ran out of steps. Done so far: {'; '.join(done)}.", spent
if __name__ == "__main__":
    tools = {"track": lambda x: "Mumbai hub", "cancel": lambda x: f"order {x} cancelled"}
    same = lambda m: {"tool": "track", "arg": 1070}; print(run("Where is 1070?", same, tools)[0]); assert "circles" in run("Where is 1070?", same, tools)[0]
    it = iter([{"tool": "cancel", "arg": 1060}] + [{"tool": "track", "arg": i} for i in range(20)]); r, s = run("x" * 2000, lambda m: next(it), tools); print(r[:90], f"(₹{s:.3f})"); assert "budget" in r and "cancelled" in r
    ok = iter([{"tool": "cancel", "arg": 1060}, {"tool": "answer", "text": "Cancelled."}]); assert run("Cancel 1060", lambda m: next(ok), tools)[0] == "Cancelled."; print("everything right")
