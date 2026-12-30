# Purpose: a customer writes: “your agent did something stupid at 14:07”. Everything that came in from outside was noted: every answer of the model, every tool. So the run can be played again without sending anything, step by step, and from any step on with a different prompt.
import hashlib, json, random
class World:          # outside: costs money and changes things
    def __init__(s, seed=0): s.r, s.mails, s.cost = random.Random(seed), [], 0.
    def model(s, prompt, seen): s.cost += .4; n = len(seen); return {"tool": ["orders", "stock", "price", "mail", "done"][min(n, 4)], "args": {"k": "KV-7"} if n < 3 else {"text": f"{'Dear customer' if 'polite' in prompt else 'Hi'}, it costs {seen[-1] if n == 3 else ''}"}, "thought": s.r.random()}
    def tool(s, name, args): name == "mail" and s.mails.append(args["text"]); return {"orders": "1 mixer", "stock": s.r.randrange(5), "price": s.r.randrange(1400, 1600), "mail": "sent"}[name]
h = lambda *x: hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()[:8]
def run(prompt, world, tape=None, until=10 ** 9):          # tape: what was noted; as long as question and note fit together nothing outside is touched
    out, seen, touched, left = [], [], 0, None
    def ask(kind, f, *x):
        nonlocal touched, left
        k, i = h(kind, *x), len(out)
        if tape and i < min(until, len(tape)) and left is None:
            if tape[i]["key"] == k: out.append(tape[i]); return tape[i]["value"]
            left = i          # here the new run leaves the old one
        touched += 1; v = f(*x); out.append(dict(key=k, kind=kind, value=v)); return v
    while True:
        a = ask("model", world.model, prompt, list(seen))
        if a["tool"] == "done": return out, touched, left
        seen.append(ask("tool", (lambda n, x: world.tool(n, x)) if not isinstance(world, Dry) else world.tool, a["tool"], a["args"]))
class Dry(World):          # for trying out: tools that change something only pretend
    def tool(s, name, args): return "sent (only pretended)" if name == "mail" else super().tool(name, args)
if __name__ == "__main__":
    w = World(3); tape, n, _ = run("answer briefly", w); print(f"14:07, for real: {n} calls to the outside, ₹{w.cost:.1f}, mails sent: {w.mails}")
    x = World(99); again, n, _ = run("answer briefly", x, tape); print(f"played again:    {n} calls to the outside, ₹{x.cost:.1f}, mails sent: {x.mails}; the same as then: {[a['value'] for a in again] == [a['value'] for a in tape]}")
    y = World(99); free, _, _ = run("answer briefly", y); print(f"without a tape:  the same? {[a['value'] for a in free] == [a['value'] for a in tape]} (price then {tape[5]['value']}, now {free[5]['value']}), and one more mail: {y.mails}")
    z = Dry(99); new, n, left = run("answer politely, polite", z, tape); print(f"new prompt:      leaves the tape at step {left}, {n} calls, mails sent: {z.mails}\nfrom step 6 on:  ", end=""); q = Dry(99); part, n, _ = run("answer briefly", q, tape, until=6); print(f"{n} calls instead of {len(tape)}, ₹{q.cost:.1f} instead of ₹{w.cost:.1f}")
