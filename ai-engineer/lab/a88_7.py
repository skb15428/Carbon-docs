# Purpose: the exercise. A guard around any agent: limits for steps, money and time, recognises circles, a fuse per tool, sorts errors (wait, explain, give up), and always ends with an honest answer. The "model" is a list of steps, so that all of it can be tested in milliseconds.
import collections
class Stop(Exception): pass
class Guard:
    def __init__(self, tools, steps=12, rupees=5., seconds=60., repeats=2, fuse=3): self.tools, self.max, self.repeats, self.fuse, self.used, self.seen, self.bad, self.log, self.clock = tools, dict(steps=steps, rupees=rupees, seconds=seconds), repeats, fuse, collections.Counter(), collections.Counter(), collections.Counter(), [], 0.
    def spend(self, **k):
        self.used.update(k)
        for name, lim in self.max.items():
            if self.used[name] > lim: raise Stop(f"limit reached: {name}")
    def call(self, tool, x):
        self.spend(steps=1); self.seen[tool, x] += 1
        if self.seen[tool, x] > self.repeats + 1: raise Stop(f"going in a circle: {tool}({x})")
        if self.seen[tool, x] > 1: return "You have already done exactly this, the result is above. Do something else, or answer."
        if self.bad[tool] >= self.fuse: return f"{tool} isn't available at the moment. Work without it, or say so."
        for wait in (0, 1, 3):                                                # passes by itself? then the program tries again, the model doesn't notice
            self.spend(seconds=wait)
            try: out = self.tools[tool](x); self.bad[tool] = 0; return out
            except TimeoutError as e: err = str(e)
            except (KeyError, ValueError) as e: return f"error: {e}. Known are: {', '.join(self.tools)}" if tool not in self.tools else f"error in the input: {e}"
            except ConnectionError as e: err = str(e); break
        self.bad[tool] += 1; self.seen[tool, x] -= 1; return f"error: {tool} isn't answering ({err})"
    def run(self, model):
        try:
            for tool, x, price in model:
                self.spend(rupees=price)
                if tool == "answer": return "answered", x
                self.log.append((tool, x, self.call(tool, x)))
            raise Stop("no answer")
        except Stop as e: done = [f"{t}({x})" for t, x, o in self.log if not str(o).startswith(("error", "You have", *(f"{t} isn't" for t in self.tools)))]; return "handed over", f"I couldn't finish this ({e}). Done so far: {', '.join(done) or 'nothing'}. A colleague will take over."
if __name__ == "__main__":
    n = collections.Counter()
    def order(x): return {"1042": "shipped"}[x]
    def shaky(x): n["shaky"] += 1; return "14 pieces" if n["shaky"] % 3 == 0 else (_ for _ in ()).throw(TimeoutError("busy"))
    def down(x): n["down"] += 1; raise ConnectionError("refused")
    T = {"order": order, "stock": shaky, "courier": down}; P = .3
    for name, steps in (("everything all right", [("order", "1042", P), ("answer", "It has been shipped.", P)]), ("a tool that’s busy twice", [("stock", "KT-17", P), ("answer", "14 are left.", P)]), ("round in circles", [("order", "1042", P)] * 9), ("wrong input, then right", [("order", "42", P), ("order", "1042", P), ("answer", "Shipped.", P)]), ("courier is down", [("courier", str(i), P) for i in range(6)] + [("answer", "I can't reach the courier just now.", P)]), ("too dear", [("order", "1042", 2.), ("stock", "A", 2.), ("stock", "B", 2.), ("answer", "…", 2.)])):
        g = Guard(T); end, text = g.run(steps); print(f"{name:26} {end:11} | steps {g.used['steps']}, ₹{g.used['rupees']:.1f}, waited {g.used['seconds']:.0f} s | {text}")
    print(f"the courier was really called {n['down']} times, although the agent wanted it 6 times")
