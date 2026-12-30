# Purpose: 100 milliseconds for “is this payment fraud?”, and the model's only a small part of it. Where does the budget go, what happens at the slowest 1%, and what does a time limit per step bring?
import numpy as np
STEPS = {"network, there and back": (12, .35), "inputs from the online table": (9, .6), "inputs from the service of another team": (22, .75), "model": (4, .25), "write the log": (6, .5)}          # middle in ms, how much it varies
def draw(m, s, r, n): return m * np.exp(r.normal(0, s, n))
def run(limits={}, beside=(), skip=(), n=400_000, seed=0):
    r = np.random.default_rng(seed); T = {k: draw(m, s, r, n) for k, (m, s) in STEPS.items()}; late = {k: (T[k] > v).mean() for k, v in limits.items()}; T = {k: np.minimum(v, limits.get(k, np.inf)) for k, v in T.items() if k not in skip}; side = np.maximum.reduce([T[k] for k in beside]) if beside else 0; return sum(v for k, v in T.items() if k not in beside) + side, late, T
if __name__ == "__main__":
    t, _, T = run(); print("step                                      | middle | slowest 1%"); [print(f"{k:41} | {np.median(v):4.0f} ms | {np.quantile(v, .99):4.0f} ms") for k, v in T.items()]; print(f"{'one after the other':41} | {np.median(t):4.0f} ms | {np.quantile(t, .99):4.0f} ms   over 100 ms: {(t > 100).mean():.1%}\n")
    A, B = "inputs from the online table", "inputs from the service of another team"
    for n, k in (("both inputs side by side", dict(beside=(A, B))), ("+ log written afterwards", dict(beside=(A, B), skip=("write the log",))), ("+ time limit 45 ms for the other team", dict(beside=(A, B), skip=("write the log",), limits={B: 45}))): t, late, _ = run(**k); print(f"{n:41} | {np.median(t):4.0f} ms | {np.quantile(t, .99):4.0f} ms   over 100 ms: {(t > 100).mean():.2%}" + (f"; {late[B]:.0%} of the time without its value" if late else ""))
    print("\na model twice as quick would bring 2 ms. The slowest neighbour decides")
