# Purpose: sixteen questions, four customers, four different additions. Three ways to calculate it: one customer after the other, melt the addition into the weights and out again, or all in one group with each row's own addition. Is the result the same, and how long does it take?
import time, torch
from adapters import CTX, CUST, Multi, base, data, loaded
if __name__ == "__main__":
    M = loaded(); X = torch.stack([data(CUST[i % 4], 60, 7 + i)[:96] for i in range(16)]); who = [i % 4 for i in range(16)]
    def turns(): Y = [None] * 16; [Y.__setitem__(i, y) for c in range(4) for idx in [[i for i in range(16) if who[i] == c]] for i, y in zip(idx, M(X[idx], [c] * 4))]; return torch.stack(Y)
    def melt():
        Y = [None] * 16
        for c in range(4):
            D = [p.B[c] @ p.A[c] for p in M.P]; [p.lin.weight.add_(d) for p, d in zip(M.P, D)]; idx = [i for i in range(16) if who[i] == c]; [Y.__setitem__(i, y) for i, y in zip(idx, M(X[idx], [-1] * 4))]; [p.lin.weight.sub_(d) for p, d in zip(M.P, D)]
        return torch.stack(Y)
    with torch.no_grad():
        def clock(f, k=30): f(); T = []; [T.append((lambda t: (f(), time.perf_counter() - t)[1])(time.perf_counter())) for _ in range(k)]; return sorted(T)[k // 2] * 1000
        ref = turns(); print("16 questions of 96 tokens, 4 customers (small model, 2 cores)\nway                                  | time   | largest difference | same token chosen")
        for n, f in (("one customer after the other", turns), ("melt in, calculate, take out", melt), ("all together, each its own addition", lambda: M(X, who)), ("for comparison: all base model", lambda: M(X, [-1] * 16))): y = f(); same = "" if "base" in n else f"{float((y - ref).abs().max()):18.6f} | {float((y.argmax(-1) == ref.argmax(-1)).float().mean()):.1%}"; print(f"{n:36} | {clock(f):3.0f} ms | {same}")
        B = Multi(base(), 16); [B.put(i, M.get(i % 4)) for i in range(16)]; print(f"\n16 questions from 16 different customers: {clock(lambda: B(X, list(range(16)))):.0f} ms; how many different ones there are doesn't matter")
