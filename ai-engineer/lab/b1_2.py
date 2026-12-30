# Purpose: step 2: every operation also learns how to pass the gradient back to its parents. First by hand in the right order, then the most common mistake: = instead of +=.
import math
from b1_1 import wrap
class Value:
    def __init__(s, data, parents=(), op=""): s.data, s.grad, s.parents, s.op, s.pass_back = float(data), 0., tuple(parents), op, lambda: None
    def __add__(s, o):
        o = o if isinstance(o, Value) else Value(o); out = Value(s.data + o.data, (s, o), "+")
        def back(): s.grad += out.grad; o.grad += out.grad          # d(a + b)/da = 1
        out.pass_back = back; return out
    def __mul__(s, o):
        o = o if isinstance(o, Value) else Value(o); out = Value(s.data * o.data, (s, o), "×")
        def back(): s.grad += o.data * out.grad; o.grad += s.data * out.grad          # d(a · b)/da = b
        out.pass_back = back; return out
    def tanh(s):
        t = math.tanh(s.data); out = Value(t, (s,), "tanh")
        def back(): s.grad += (1 - t * t) * out.grad          # with the RESULT t, not with the input
        out.pass_back = back; return out
if __name__ == "__main__":
    x, w, b = Value(2.), Value(-.4), Value(1.); m = x * w; n = m + b; y = n.tanh(); y.grad = 1.; [v.pass_back() for v in (y, n, m)]; print(f"y = tanh(x·w + b) = {y.data:.4f}\nby our program: dy/dx {x.grad:.4f}, dy/dw {w.grad:.4f}, dy/db {b.grad:.4f}")
    f = lambda x, w, b: math.tanh(x * w + b); h = 1e-6; print(f"by wiggling:    dy/dx {(f(2 + h, -.4, 1) - f(2 - h, -.4, 1)) / 2 / h:.4f}, dy/dw {(f(2, -.4 + h, 1) - f(2, -.4 - h, 1)) / 2 / h:.4f}, dy/db {(f(2, -.4, 1 + h) - f(2, -.4, 1 - h)) / 2 / h:.4f}")
    a = Value(3.); q = a * a; q.grad = 1.; q.pass_back(); print(f"\na · a with a = 3: gradient {a.grad:.0f} (right: 6)")
    a = Value(3.); q = a * a; q.grad = 1.; a.grad = a.data * q.grad; a.grad = a.data * q.grad; print(f"with = instead of +=: {a.grad:.0f}. The second way overwrites the first, and no error message comes")
