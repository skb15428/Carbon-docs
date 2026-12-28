# Purpose: the agent loop itself, small enough to write on a whiteboard, with three brakes. Tested without any model: a "brain" that plays from a list. That way you can test the loop in milliseconds and without costs.
def agent(task, brain, tools, max_steps=8, budget=2.0):                       # brain(messages) → (tool, argument, cost in rupees)
    messages, seen, spent = [("user", task)], set(), 0.
    for n in range(1, max_steps + 1):
        tool, arg, cost = brain(messages); spent += cost
        if tool == "answer": return {"end": "answered", "text": arg, "steps": n, "spent": round(spent, 2)}
        if spent > budget: return {"end": "budget used up", "text": "I'll pass you on to a colleague.", "steps": n, "spent": round(spent, 2)}
        if (tool, arg) in seen: return {"end": "same call again", "text": "I'll pass you on to a colleague.", "steps": n, "spent": round(spent, 2)}
        seen.add((tool, arg))
        try: result = tools[tool](arg)
        except KeyError: result = f"error: there is no tool {tool}. There are: {', '.join(tools)}"
        except Exception as e: result = f"error: {type(e).__name__}: {e}"    # an error is a result: the model may react to it
        messages += [("model", f"{tool}({arg})"), ("tool", str(result))]
    return {"end": "step limit", "text": "I'll pass you on to a colleague.", "steps": n, "spent": round(spent, 2)}
def play(*moves, cost=.1): it = iter(moves); return lambda messages: (*next(it), cost)                                                       # a brain that simply plays its list
tools = {"find_order": lambda x: {"id": 1070, "status": "shipped"}, "track": lambda x: "Mumbai hub", "divide": lambda x: 1 / int(x)}
tests = {"finds and answers": (play(("find_order", "Divya"), ("track", "1070"), ("answer", "In Mumbai.")), {}, "answered"), "asks the same again": (play(("track", "1"), ("track", "1"), ("track", "1")), {}, "same call again"),
         "never comes to an end": (play(*[("track", str(i)) for i in range(99)]), {}, "step limit"), "gets too expensive": (play(*[("track", str(i)) for i in range(99)], cost=.9), {}, "budget used up"),
         "unknown tool, recovers": (play(("teleport", "x"), ("answer", "Sorry.")), {}, "answered"), "tool crashes, recovers": (play(("divide", "0"), ("answer", "That doesn't work.")), {}, "answered")}
for name, (brain, kw, want) in tests.items(): r = agent("Where is my parcel?", brain, tools, **kw); print(f"{'ok ' if r['end'] == want else 'BAD'} {name:24} → {r['end']:16} after {r['steps']} steps, ₹{r['spent']:.2f}: {r['text']}")
