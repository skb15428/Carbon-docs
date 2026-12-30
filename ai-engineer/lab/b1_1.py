# Purpose: step 1: a number that remembers where it came from. Nothing is differentiated yet; we only record the sum as a graph and look at it.
class Value:
    def __init__(s, data, parents=(), op="", name=""): s.data, s.parents, s.op, s.name = float(data), tuple(parents), op, name
    def __add__(s, o): o = wrap(o); return Value(s.data + o.data, (s, o), "+")
    def __mul__(s, o): o = wrap(o); return Value(s.data * o.data, (s, o), "×")
    def __radd__(s, o): return s + o          # 2 + x: Python asks the 2 first, it doesn't know what to do, then it asks x
    def __rmul__(s, o): return s * o
    def __neg__(s): return s * -1
    def __sub__(s, o): return s + -wrap(o)
    def __rsub__(s, o): return -s + o
    def __repr__(s): return f"{s.name or s.op or 'number'}={s.data:g}"
wrap = lambda x: x if isinstance(x, Value) else Value(x)          # an ordinary 2 becomes a Value without parents
def show(v, depth=0, seen=None):
    seen = set() if seen is None else seen; print("   " * depth + repr(v) + (f"   ({v.op})" if v.op and v.name else "") + ("   ← seen already" if id(v) in seen and v.parents else ""))
    if id(v) in seen: return
    seen.add(id(v)); [show(p, depth + 1, seen) for p in v.parents]
if __name__ == "__main__":
    a, b, c = Value(2, name="a"), Value(-3, name="b"), Value(10, name="c"); e = a * b; e.name = "e"; d = e + c; d.name = "d"; L = d * e; L.name = "L"; show(L)
    count = lambda v, s: s if id(v) in s else (s.add(id(v)), [count(p, s) for p in v.parents], s)[-1]
    print("\nvalues in the graph:", len(count(L, set())), "| e is used twice but exists once:", L.parents[1] is d.parents[0]); print("2 + a =", (2 + a).data, "| 1 - a =", (1 - a).data)
