# Purpose: solution to the exercise, and the usual next question: the same engine for whole tables (NumPy). Adding, multiplying, matrix products, with shapes that are stretched when calculating and have to be folded up again on the way back.
import numpy as np, time
def fold(g, shape):          # a (3,) was stretched to (30, 3): so its gradient's the sum over the 30
    while g.ndim > len(shape): g = g.sum(0)
    for i, n in enumerate(shape): g = g.sum(i, keepdims=True) if n == 1 and g.shape[i] != 1 else g
    return g
class Array:
    def __init__(s, data, parents=(), back=None): s.data, s.parents, s.pass_back = np.asarray(data, float), parents, back or (lambda g: ()); s.grad = np.zeros_like(s.data)
    def __add__(s, o): o = o if isinstance(o, Array) else Array(o); return Array(s.data + o.data, (s, o), lambda g: (g, g))
    def __mul__(s, o): o = o if isinstance(o, Array) else Array(o); return Array(s.data * o.data, (s, o), lambda g: (g * o.data, g * s.data))
    def __matmul__(s, o): return Array(s.data @ o.data, (s, o), lambda g: (g @ o.data.T, s.data.T @ g))
    def tanh(s): t = np.tanh(s.data); return Array(t, (s,), lambda g: ((1 - t * t) * g,))
    def relu(s): return Array(np.maximum(s.data, 0), (s,), lambda g: (g * (s.data > 0),))
    def mean(s): return Array(s.data.mean(), (s,), lambda g: (np.full_like(s.data, g / s.data.size),))
    def __rmul__(s, o): return s * o
    def __radd__(s, o): return s + o
    def backward(s):
        order, seen, st = [], set(), [(s, False)]
        while st:
            x, done = st.pop()
            if done: order.append(x); continue
            if id(x) in seen: continue
            seen.add(id(x)); st.append((x, True)); st += [(p, False) for p in x.parents]
        for x in order: x.grad = np.zeros_like(x.data) if x.parents else x.grad
        s.grad = np.ones_like(s.data)
        for x in reversed(order):
            for p, g in zip(x.parents, x.pass_back(x.grad)): p.grad = p.grad + fold(g, p.data.shape)
if __name__ == "__main__":
    import torch
    r = np.random.default_rng(0); X, y = r.normal(size=(30, 2)), r.choice([-1., 1.], (30, 1)); S = [(2, 16), (16,), (16, 16), (16,), (16, 1), (1,)]; W = [r.normal(size=s) * .3 for s in S]
    def loss(W, X, y): h = (X @ W[0] + W[1]).tanh(); h = (h @ W[2] + W[3]).tanh(); d = ((h @ W[4] + W[5]) * (-1. * y) + 1.).relu(); return (d * d).mean()
    A = [Array(w) for w in W]; L = loss(A, Array(X), y); L.backward(); T = [torch.tensor(w, requires_grad=True) for w in W]; M = loss(T, torch.tensor(X), torch.tensor(y)); M.backward(); e = max(np.abs(a.grad - t.grad.numpy()).max() for a, t in zip(A, T)); print(f"loss {L.data:.6f} and {M.item():.6f}, largest difference of a gradient {e:.0e}"); assert e < 1e-12
    a = Array(np.ones((4, 3))); b = Array(np.ones(3)); c = Array(np.ones((4, 1))); ((a + b) * c).mean().backward(); assert b.grad.shape == (3,) and c.grad.shape == (4, 1) and np.allclose(b.grad, 1 / 3) and np.allclose(c.grad, .5); q = Array([3.]); (q * q).mean().backward(); assert q.grad[0] == 6
    f = lambda: (lambda A: loss(A, Array(X), y).backward())([Array(w) for w in W]); f(); t = time.perf_counter(); [f() for _ in range(200)]; t = (time.perf_counter() - t) * 5
    from b1_4 import train; import gc; gc.freeze()          # otherwise the tidying up counts all of PyTorch too
    train(steps=20); one = train.ms; print(f"one training step, 30 points, 337 numbers: single numbers {one:.0f} ms, whole tables {t:.2f} ms = {one / t:.0f} times as fast"); print("everything right")
