# Purpose: a spreadsheet that refuses cycles: each cell holds a number or a formula like =A1*A2; setting a formula that would make a loop is refused with the loop shown, a sheet loaded with loops marks them, and a change recomputes only the cells that depend on it, in order, without recursion.
import ast, operator, re, time
from collections import defaultdict, deque
REF = re.compile(r"\b[A-Z]{1,2}[0-9]{1,5}\b")
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.USub: operator.neg}
def calc(expr, val):                                                           # safe arithmetic: numbers, cells, + − × ÷, brackets
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return n.value
        if isinstance(n, ast.Name): return val(n.id)
        if isinstance(n, ast.BinOp): return OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp): return OPS[type(n.op)](ev(n.operand))
        raise ValueError("not allowed")
    return ev(ast.parse(expr, mode="eval"))
class Sheet:
    def __init__(self): self.text, self.val, self.reads, self.readers, self.recomputed = {}, {}, defaultdict(set), defaultdict(set), 0
    def _loop(self, cell, refs):                                                # is `cell` reachable from its new refs? return the path
        stack, seen = [(r, [cell, r]) for r in refs], set()
        while stack:
            c, path = stack.pop()
            if c == cell: return path
            if c in seen: continue
            seen.add(c); stack += [(n, path + [n]) for n in self.reads[c]]
        return None
    def set(self, cell, text):
        refs = set(REF.findall(text)) if str(text).startswith("=") else set()
        if (loop := self._loop(cell, refs)): return "REFUSED, loop: " + " → ".join(loop)
        for r in self.reads[cell]: self.readers[r].discard(cell)
        self.reads[cell] = refs; self.text[cell] = text
        for r in refs: self.readers[r].add(cell)
        self._recompute(cell); return "OK"
    def _one(self, c):
        t = self.text.get(c, 0); self.recomputed += 1
        try: self.val[c] = calc(t[1:], lambda r: self.val.get(r, 0)) if str(t).startswith("=") else float(t)
        except ZeroDivisionError: self.val[c] = float("nan")
    def _recompute(self, start):                                                # only the cells downstream, each after what it reads
        todo, q = {start}, deque([start])
        while q:
            for n in self.readers[q.popleft()]:
                if n not in todo: todo.add(n); q.append(n)
        need = {c: len(self.reads[c] & todo) for c in todo}; ready = deque(c for c in todo if need[c] == 0)
        while ready:
            c = ready.popleft(); self._one(c)
            for n in self.readers[c]:
                if n in need: need[n] -= 1; ready.append(n) if need[n] == 0 else None
def load(cells):                                                               # a sheet from a file may already contain loops: mark them
    reads = {c: set(REF.findall(t)) if str(t).startswith("=") else set() for c, t in cells.items()}
    colour, bad = {}, set()                                                    # white (absent), grey = on the current path, black = done
    for s in cells:
        if s in colour: continue
        stack = [(s, iter(reads[s]))]; colour[s] = "grey"; path = [s]
        while stack:
            c, it = stack[-1]; n = next(it, None)
            if n is None: colour[c] = "black"; stack.pop(); path.pop(); continue
            if n not in cells: continue
            if colour.get(n) == "grey": bad |= set(path[path.index(n):])        # back to a cell on the path: a loop
            elif n not in colour: colour[n] = "grey"; stack.append((n, iter(reads[n]))); path.append(n)
    return bad

s = Sheet()
for cell, text in [("A1", 1200), ("A2", 3), ("A3", "=A1*A2"), ("A4", "=A3*0.18"), ("A5", "=A3+A4")]: s.set(cell, text)
print(f"  sofa ₹1,200 × 3, tax 18%: A3 = {s.val['A3']:,.0f}, A4 = {s.val['A4']:,.0f}, A5 = {s.val['A5']:,.0f}")
for cell, text in [("A1", "=A5/3"), ("A2", "=A2+1"), ("A1", 1500)]:
    print(f"  set {cell} to {str(text):6} → {s.set(cell, text)}")
print(f"  A5 is now {s.val['A5']:,.0f}")
print(f"loaded sheet with loops B1→B2→B3→B1 and C1→C1: cells marked as loops {sorted(load({'B1': '=B2', 'B2': '=B3', 'B3': '=B1+1', 'B4': '=B1', 'C1': '=C1', 'D1': 5}))}")

big = Sheet(); cols = [chr(65 + i // 26) + chr(65 + i % 26) for i in range(100)]
for c in cols:
    big.set(f"{c}1", 1)
    for r in range(2, 101): big.set(f"{c}{r}", f"={c}{r - 1}+1")            # 100 columns of 100 cells, each = the one above + 1
big.recomputed = 0; t0 = time.perf_counter(); big.set("AE1", 50); t_one = time.perf_counter() - t0
print(f"\n10,000 cells: changing AE1 recomputed {big.recomputed} cells in {t_one * 1e3:.1f} ms; AE100 = {big.val['AE100']:.0f}")
t0 = time.perf_counter()
for c in big.text: big._one(c)
print(f"recomputing all 10,000 cells after every change: {(time.perf_counter() - t0) * 1e3:.0f} ms")
chain = {f"Z{i}": f"=Z{i - 1}+1" for i in range(2, 5001)}; chain["Z1"] = 1
def naive(c): t = chain[c]; return naive(t[1:t.index("+")]) + 1 if str(t).startswith("=") else t
try: naive("Z5000")
except RecursionError: print("a recursive evaluator on a chain of 5,000 cells, no loop at all: RecursionError")
ch = Sheet()
for c in ["Z1"] + [f"Z{i}" for i in range(2, 5001)]: ch.set(c, chain[c])
print(f"the same chain here: Z5000 = {ch.val['Z5000']:.0f}")
