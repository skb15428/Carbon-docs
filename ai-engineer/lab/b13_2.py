# Purpose: step 2: tools with typed arguments. A small decorator reads the type hints and makes the schema; the program checks every call before it runs. Measured: free text against typed arguments on the 24 tasks, and what the checks catch.
import inspect, json, re, typing
import desk
from lab import chat
CODES = tuple(desk.STOCK)
REG = {}
def tool(f):          # name, description and argument types come from the function itself
    T = typing.get_type_hints(f); args = {k: ({"type": "integer"} if v is int else {"type": "string", "enum": list(typing.get_args(v))} if typing.get_origin(v) is typing.Literal else {"type": "string"}) for k, v in T.items() if k != "return"}
    REG[f.__name__] = {"run": f, "doc": f.__doc__, "args": args}; return f
@tool
def find_order(query: str):
    "look up orders by order number, phone number or name"
    return desk.find_order(DB, query)
@tool
def track(order: int):
    "where is the parcel of a shipped order"
    return desk.track(DB, order)
@tool
def stock(product: typing.Literal[CODES]):
    "how many pieces of a product are left"
    return desk.stock(DB, product)
@tool
def handbook(question: str):
    "search the shop's rules and manuals"
    return desk.handbook(DB, question)
@tool
def cancel(order: int):
    "cancel an order that is still processing"
    return desk.cancel(DB, order)
@tool
def refund(order: int):
    "pay the money back for a cancelled order"
    return desk.refund(DB, order)
@tool
def note(text: str):
    "leave a note for a human colleague"
    return desk.note(DB, text)
def schema():          # one shape for all: the tool's name from a fixed list, and every argument any tool knows. Which ones a tool needs is checked afterwards
    args = {k: v for r in REG.values() for k, v in r["args"].items()} | {"text": {"type": "string"}}
    return {"type": "json_object", "schema": {"type": "object", "properties": {"tool": {"type": "string", "enum": [*REG, "answer"]}, "args": {"type": "object", "properties": args}}, "required": ["tool", "args"]}}
def rules(): return "You are the service agent of the shop Kaveri Home. Tools:\n" + "\n".join(f"- {n}({', '.join(f'{k}: {v.get('type')}' for k, v in r['args'].items())}): {r['doc']}" for n, r in REG.items()) + "\n- answer(text): reply to the customer and finish\nReply with JSON: {\"tool\": name, \"args\": {...}}. You know nothing about orders yourself, so look them up first. When the job is done, use answer with one short sentence."
def check(call):          # what the grammar can't promise: ranges, known names, required arguments
    n, a = call.get("tool"), call.get("args", {})
    if n == "answer": return None
    if n not in REG: return f"there is no tool {n!r}; tools are {', '.join(REG)}"
    if extra := set(a) - set(REG[n]["args"]): return f"{n} takes only {', '.join(REG[n]['args'])}, not {', '.join(sorted(extra))}"
    for k, s in REG[n]["args"].items():
        if k not in a: return f"{n} needs {k}"
        if s["type"] == "integer" and not (isinstance(a[k], int) and 1000 <= a[k] <= 9999): return f"{k} must be a 4-digit order number, got {a[k]!r}"
        if "enum" in s and a[k] not in s["enum"]: return f"{k} must be one of {', '.join(s['enum'])}"
    return None
DB = None
def model(m):
    t = chat(m, max_tokens=120, response_format=schema())
    try: return json.loads(t)
    except ValueError: return {"tool": "answer", "args": {"text": t[:80]}}
def run(task, decide=model, limit=6, send_errors=True, hints=False):
    global DB; DB = desk.world(); desk.HINTS = hints; m = [{"role": "system", "content": rules()}, {"role": "user", "content": task}]; steps = []
    while len(steps) < limit:
        c = decide(m); m.append({"role": "assistant", "content": json.dumps(c)})
        if c["tool"] == "answer": return c["args"].get("text", ""), steps, DB, m
        bad = check(c); out = f"error: {bad}" if bad else REG[c["tool"]]["run"](**c["args"])
        if out.startswith("error") and not send_errors: steps.append((c, out)); return "", steps, DB, m          # stop at the first error
        steps.append((c, out)); m.append({"role": "user", "content": f"Result of {c['tool']}: {out}"})
    return "", steps, DB, m
if __name__ == "__main__":
    print(rules()[:420], "…\n"); print("check:", check({"tool": "cancel", "args": {"order": 51}}), "|", check({"tool": "stock", "args": {"product": "MX410"}}), "|", check({"tool": "refund", "args": {}}))
    R = [run(t) for t, n, c in desk.TASKS]; ok = [bool(c(db, a)) for (t, n, c), (a, s, db, m) in zip(desk.TASKS, R)]; caught = sum(o.startswith("error: ") and ("must be" in o or "needs" in o or "takes only" in o or "there is no tool" in o) for a, s, db, m in R for _, o in s)
    print(f"\ntyped arguments, 24 tasks: {sum(ok)} done; calls stopped by the check before running: {caught}; tool calls in all: {sum(len(s) for a, s, db, m in R)}")
    import b13_1; print(f"free text (step 1), the same 24: {sum((lambda a, s, db: bool(c(db, a)))(*b13_1.loop(t, b13_1.model, tuple(desk.TOOLS))) for t, n, c in desk.TASKS)} done")
