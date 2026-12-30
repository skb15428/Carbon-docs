# Purpose: step 3: in what order do the gradients go back? A value may only pass on when it's got everything itself. Three orders are tried out: just run on, layer by layer, and sorted.
import sys, time
from b1_2 import Value
def backward(v):          # sorted: parents always come before their children in the list; then go through it from the back. Without recursion, so any depth works
    order, seen, stack = [], set(), [(v, False)]
    while stack:
        x, done = stack.pop()
        if done: order.append(x); continue
        if x in seen: continue
        seen.add(x); stack.append((x, True)); stack += [(p, False) for p in x.parents if p not in seen]
    v.grad = 1.
    for x in reversed(order): x.pass_back()
    return len(order)
def run_on(v): v.pass_back(); [run_on(p) for p in v.parents]          # naive: pass on, then straight on to the parents
def layers(v):          # layer by layer from the top, each value once
    seen, now = {v}, [v]
    while now:
        for x in now: x.pass_back()
        now = [p for p in dict.fromkeys(p for x in now for p in x.parents) if p not in seen]; seen |= set(now)
def example(): a = Value(2.); b = a * 3; c = b * b; d = b + 1; L = c * d + b; return a, L          # b goes to three places, on ways of different lengths
if __name__ == "__main__":
    f = lambda a: (3 * a) ** 2 * (3 * a + 1) + 3 * a; h = 1e-6; print(f"by wiggling: dL/da = {(f(2 + h) - f(2 - h)) / 2 / h:.1f}")
    for n, go in (("run on to the parents", run_on), ("layer by layer", layers), ("sorted", backward)): a, L = example(); L.grad = 1.; go(L); print(f"   {n:24} {a.grad:8.1f}")
    print("\na + a, the result + itself, … n times: how many steps?"); calls = [0]
    def count(v): calls[0] += 1; [count(p) for p in v.parents]
    for n in (5, 10, 20):
        v = Value(1.)
        for _ in range(n): v = v + v
        calls[0] = 0; count(v); print(f"   n = {n:2}: running on {calls[0]:9,} steps, sorted {backward(v)}")
    v = x = Value(1.)
    for _ in range(50_000): v = v + .001
    t = time.perf_counter(); n = backward(v); print(f"\na chain of 50,000 additions: gradient {x.grad:.0f} in {(time.perf_counter() - t) * 1000:.0f} ms (Python's recursion limit is {sys.getrecursionlimit():,})")
