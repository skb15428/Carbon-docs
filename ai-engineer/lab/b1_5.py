# Purpose: step 5: is it right? 300 random sums, calculated by our program and by PyTorch. Then four mistakes are planted on purpose: which test notices which?
import math, random, torch
import b1_2, b1_3
def build(V, xs, r, n=12):          # a random sum from three inputs; earlier results are used again
    S = list(xs)
    for _ in range(n): a, b = r.choice(S[-6:]), r.choice(S); k = r.random(); S.append(a + b if k < .4 else a * b * .5 if k < .8 else a.tanh())
    return S[-1] * S[-2] + S[len(S) // 2]
def compare(n=300, V=b1_2.Value, back=b1_3.backward, seed=0):          # → largest relative mistake, share of wrong ones
    bad = 0; worst = 0.
    for k in range(n):
        x = [random.Random(seed + k).uniform(-2, 2) + .1 * i for i in range(3)]; A = [V(v) for v in x]; L = build(V, A, random.Random(k)); back(L); T = [torch.tensor(v, dtype=torch.float64, requires_grad=True) for v in x]; M = build(None, T, random.Random(k)); M.backward(); G = [0. if t.grad is None else t.grad.item() for t in T]; e = max(abs(a.grad - g) / (1 + abs(g)) for a, g in zip(A, G)); bad += e > 1e-9; worst = max(worst, e)
    return worst, bad / n
class Overwrites(b1_2.Value):          # = instead of +=
    def __mul__(s, o):
        o = o if isinstance(o, b1_2.Value) else type(s)(o); out = type(s)(s.data * o.data, (s, o), "×")
        def back(): s.grad = o.data * out.grad; o.grad = s.data * out.grad
        out.pass_back = back; return out
    def __add__(s, o):
        o = o if isinstance(o, b1_2.Value) else type(s)(o); out = type(s)(s.data + o.data, (s, o), "+")
        def back(): s.grad += out.grad; o.grad += out.grad
        out.pass_back = back; return out
    def tanh(s): t = math.tanh(s.data); out = type(s)(t, (s,), "tanh"); out.pass_back = lambda: setattr(s, "grad", s.grad + (1 - t * t) * out.grad); return out
class WrongTanh(Overwrites):          # derivative with the input instead of the result
    def __mul__(s, o):
        o = o if isinstance(o, b1_2.Value) else type(s)(o); out = type(s)(s.data * o.data, (s, o), "×")
        def back(): s.grad += o.data * out.grad; o.grad += s.data * out.grad
        out.pass_back = back; return out
    def tanh(s): t = math.tanh(s.data); out = type(s)(t, (s,), "tanh"); out.pass_back = lambda: setattr(s, "grad", s.grad + (1 - s.data ** 2) * out.grad); return out
def easy(V, back):          # the test most people write: x·w + b, each value used once
    x, w, b = V(2.), V(-3.), V(1.); L = x * w + b; back(L); return abs(x.grad + 3) < 1e-9 and abs(w.grad - 2) < 1e-9 and b.grad == 1
def twice(V, back): a = V(3.); L = a * a; back(L); return abs(a.grad - 6) < 1e-9
def again(V, back):          # two steps one after the other, cleared in between
    a = V(3.); L = a * 2; back(L); a.grad = 0.; L = a * 2; back(L); return abs(a.grad - 2) < 1e-9
if __name__ == "__main__":
    w, b = compare(); print(f"300 random sums: largest difference to PyTorch {w:.0e}, wrong ones {b:.0%}\n\nplanted mistake                     | x·w + b | a · a | 300 random sums against PyTorch"); yes = lambda ok: "ok" if ok else "NOTICED"; lay = lambda v: (setattr(v, "grad", 1.), b1_3.layers(v))
    for n, V, back in (("none", b1_2.Value, b1_3.backward), ("= instead of +=", Overwrites, b1_3.backward), ("tanh: 1 − x² instead of 1 − t²", WrongTanh, b1_3.backward), ("layer by layer instead of sorted", b1_2.Value, lay)): e, q = compare(V=V, back=back); print(f"{n:36}| {yes(easy(V, back)):7} | {yes(twice(V, back)):7} | {'ok' if q == 0 else f'NOTICED ({q:.0%} of the sums wrong)'}")
