# Purpose: step 4: a small network made only of these numbers learns two interlocking half-moons. 337 numbers to turn, no library. And what happens if you forget to clear the gradients.
import math, random, time
from b1_2 import Value
from b1_3 import backward
class Neuron:
    def __init__(s, n, bent=True): s.w, s.b, s.bent = [Value(random.gauss(0, 1) / n ** .5) for _ in range(n)], Value(0.), bent
    def __call__(s, x):
        z = s.b
        for w, a in zip(s.w, x): z = z + w * a
        return z.tanh() if s.bent else z
    def numbers(s): return s.w + [s.b]
class Net:
    def __init__(s, *size): s.L = [[Neuron(a, i < len(size) - 2) for _ in range(b)] for i, (a, b) in enumerate(zip(size, size[1:]))]
    def __call__(s, x):
        for layer in s.L: x = [n(x) for n in layer]
        return x[0]
    def numbers(s): return [v for layer in s.L for n in layer for v in n.numbers()]
def moons(n, r):
    out = []
    for i in range(n): a = math.pi * r.random(); u = i % 2; out.append(((math.cos(a) if u else 1 - math.cos(a)) + r.gauss(0, .1) - .5, (math.sin(a) if u else .5 - math.sin(a)) + r.gauss(0, .1) - .25, 1 if u else -1))
    return out
def train(clear=True, steps=120, seed=1):
    random.seed(seed); r = random.Random(seed); D, T = moons(100, r), moons(300, r); net = Net(2, 16, 16, 1); P = net.numbers(); log = []; size = []; t0 = time.perf_counter()
    for k in range(steps):
        L = Value(0.)
        for a, b, y in r.sample(D, 30): d = net([a, b]) * -y + 1; L = L + (d * d if d.data > 0 else Value(0.)) * (1 / 30)          # wrong side or too near to the border: costs something
        if clear:
            for p in P: p.grad = 0.
        size.append(backward(L)); lr = .3 * (1 - .9 * k / steps)
        for p in P: p.data -= lr * p.grad
        log.append(L.data)
    train.ms = (time.perf_counter() - t0) / steps * 1000
    right = sum((net([a, b]).data > 0) == (y > 0) for a, b, y in T) / len(T); return log, right, len(P), size, net
if __name__ == "__main__":
    log, right, n, size, net = train(); print(f"{n} numbers, {size[0]:,} values in the graph at the first step, {size[-1]:,} at the last (points that are already right cost nothing), {train.ms:.0f} ms a step\nmistake after 1, 10, 30, 120 steps:", " ".join(f"{log[i]:.3f}" for i in (0, 9, 29, 119)), f"| new points right: {right:.0%}")
    log, right, *_ = train(clear=False); print("gradients never cleared:           ", " ".join(f"{log[i]:.3f}" for i in (0, 9, 29, 119)), f"| new points right: {right:.0%}")
    print("\nwhat it's learned (# = upper moon, . = lower):"); [print("   " + "".join("#" if net([x / 9, y / 4]).data > 0 else "." for x in range(-18, 19))) for y in range(5, -6, -2)]
