# Purpose: the exercise. A small harness: rights (allow, ask, deny), hooks before and after each tool, skills loaded when needed, notes that survive the end of a session. The "model" is a list of steps, so that everything can be tested without one.
import json, os, tempfile
class Harness:
    def __init__(self, tools, rights, skills, folder, ask=lambda what: False, before=(), after=(), window=600):
        self.tools, self.rights, self.skills, self.ask, self.before, self.after, self.window = {**tools, "skill": lambda x: skills[x][1], "remember": self.remember}, {"skill": "allow", "remember": "allow", **rights}, skills, ask, before, after, window
        self.file = os.path.join(folder, "progress.jsonl"); self.log = []; notes = [json.loads(l) for l in open(self.file)] if os.path.exists(self.file) else []       # a new session begins by reading the notes
        self.context = [("system", "Skills: " + "; ".join(f"{k}: {v[0]}" for k, v in skills.items())), ("notes", "\n".join(x["note"] for x in notes) or "(first session)")]
    def remember(self, x): open(self.file, "a").write(json.dumps({"note": x}) + "\n"); return "noted"
    def call(self, tool, x):
        right = self.rights.get(tool, "ask")                                  # unknown = ask, never = allow
        for h in self.before:
            if why := h(tool, x): return f"blocked by a rule: {why}"          # the model gets the reason and can do something else
        if right == "deny" or (right == "ask" and not self.ask(f"{tool}({x})")): return f"not allowed: {tool}"
        try: out = str(self.tools[tool](x))
        except Exception as e: return f"error: {type(e).__name__}: {e}"
        for h in self.after: out += h(tool, x, out) or ""                     # e.g. the tests after each change
        return out
    def run(self, model):
        for tool, x in model:
            out = self.call(tool, x); self.log.append((tool, x, out)); self.context.append((tool, out))
            while sum(len(t) for _, t in self.context) // 4 > self.window and any(k not in ("system", "notes", "cleared") for k, _ in self.context[:-2]):       # full: old results go first, notes and rules stay
                i = next(i for i, (k, _) in enumerate(self.context) if k not in ("system", "notes", "cleared")); self.context[i] = ("cleared", f"[{self.context[i][0]}: result removed, call again if needed]")
        return self
if __name__ == "__main__":
    d = tempfile.mkdtemp(); f = {"price.py": "def price(x): return x"}
    def write(x): name, text = x; f[name] = text; return f"{name} written"
    def tests(tool, x, out):
        if tool == "write":
            ns = {}; exec(f["price.py"], ns); return "\n[hook] tests: ok" if ns["price"](100) == 118 else f"\n[hook] tests: FAILED, price(100) = {ns['price'](100)}, expected 118"
    H = lambda: Harness({"read": lambda x: f[x], "write": write, "shell": lambda x: "ok", "big": lambda x: "line " * 400}, {"read": "allow", "write": "allow", "big": "allow", "shell": "ask", "pay": "deny"}, {"tax": ("when prices are calculated", "Tax is 18 percent. Never round before the end.")}, d, before=[lambda t, x: "tests are not to be changed" if t == "write" and "test" in x[0] else None], after=[tests])
    a = H().run([("read", "price.py"), ("write", ("price.py", "def price(x): return x * 1.12")), ("skill", "tax"), ("write", ("price.py", "def price(x): return round(x * 1.18, 2)")), ("write", ("test_price.py", "pass")), ("shell", "rm -rf /"), ("pay", 100), ("big", 1), ("big", 2), ("read", "nope.py"), ("remember", "tax is in price.py and tested; next: discounts")])
    for t, x, o in a.log: print(f"{t:9} {str(x)[:52]:52} → {o[:88]!r}")
    print("context at the end:", [k for k, _ in a.context], "≈", sum(len(t) for _, t in a.context) // 4, "tokens"); print("next session starts with:", H().context[1])
