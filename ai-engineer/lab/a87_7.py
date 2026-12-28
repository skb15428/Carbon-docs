# Purpose: the exercise. A small coding agent: search, read, change by search/replace, run the tests, try again. The program protects the tests, only takes changes that fit exactly once, takes a snapshot before each one, and stops after six rounds. The "model" is a list of steps with typical mistakes, so that the agent can be tested.
import re
import box
REPO = {"shop/price.py": "TAX = 12\n\n\ndef with_tax(price):\n    return price * (1 + TAX / 100)\n\n\ndef discount(price, percent):\n    return price - percent\n", "shop/basket.py": "from price import with_tax, discount\n\n\ndef total(items, percent=0):\n    s = sum(p for _, p in items)\n    return round(with_tax(discount(s, percent)), 2)\n",
        "tests/test_price.py": "from price import with_tax, discount\nfrom basket import total\n\n\ndef test_tax(): assert round(with_tax(100), 2) == 118\ndef test_discount(): assert discount(200, 10) == 180\ndef test_total(): assert total([('KT-17', 1299), ('TS-2', 1599)], 10) == 3077.68\n"}
class Agent:
    def __init__(self, repo): self.files, self.undo, self.log = dict(repo), [], []
    def search(self, word): return "\n".join(f"{f}:{i}: {l.strip()}" for f, t in self.files.items() for i, l in enumerate(t.split("\n"), 1) if re.search(word, l)) or "nothing found"
    def read(self, f): return self.files.get(f) or f"error: no file {f}. There are: {', '.join(self.files)}"
    def change(self, f, old, new):
        if f.startswith("tests/"): return "error: tests may not be changed. Change the code, or stop and say why the test is wrong"
        t = self.files.get(f, ""); k = t.count(old)
        if k != 1: near = [l for l in t.split("\n") if old.strip().split("\n")[0].split("(")[0].strip()[:12] in l][:2]; return f"error: the old text occurs {k} times, it must be exactly 1." + (f" Did you mean: {near}" if near and not k else "")
        self.undo.append(dict(self.files)); self.files[f] = t.replace(old, new); return self.test()                       # after every change the tests run by themselves
    def test(self):
        code = "import re, sys, traceback\nfrom test_price import *\nbad = 0\nfor n, f in list(globals().items()):\n    if n.startswith('test_'):\n        try: f()\n        except Exception as e: bad += 1; print('FAILED', n, type(e).__name__, str(e)[:90])\nprint('all tests pass' if not bad else f'{bad} failed')"
        r = box.run("import sys; sys.path.insert(0, '/work')\n" + code, files={f.split("/")[1]: t for f, t in self.files.items()}, seconds=5); box.clean(r); return r["out"].strip()
    def run(self, model, limit=6):
        rounds = 0
        for tool, *args in model:
            out = getattr(self, tool)(*args); self.log.append((tool, args[0] if args else "", out)); rounds += tool in ("change", "test")
            if out.endswith("all tests pass"): return "done"
            if rounds >= limit: return "limit reached: to a person, with what's there"
        return "gave up"
if __name__ == "__main__":
    a = Agent(REPO); steps = [("test",), ("search", "TAX"), ("read", "shop/price.py"), ("change", "tests/test_price.py", "== 118", "== 112"), ("change", "shop/price.py", "TAX=12", "TAX = 18"), ("change", "shop/price.py", "TAX = 12", "TAX = 18"), ("change", "shop/price.py", "return price - percent", "return price * (1 - percent / 100)")]
    print("result:", a.run(steps)); [print(f"  {t:7} {str(x)[:22]:22} → " + o.replace("\n", " ⏎ ")[:150]) for t, x, o in a.log]; print("changed files:", [f for f in REPO if a.files[f] != REPO[f]], "| snapshots to go back to:", len(a.undo))
