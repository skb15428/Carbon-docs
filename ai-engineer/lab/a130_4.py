# Purpose: DoRA separates how strong a row of the table is from the direction it points in, and learns both. Does that help? The same rank, three starting points each, so that luck doesn't decide.
import numpy as np
from tune import TEST, keep, loss, make, score, tuned
if __name__ == "__main__":
    V = make(64, 994); print("rank 4, 400 steps | loss on new messages, three tries | fields right, three tries      | weights learnt")
    for how in ("lora", "dora"):
        M = [keep(f"{how}-r4-s{s}", lambda: tuned(lr=1e-2, how=how, rank=4, seed=s)) for s in range(3)]; L, F = [float(loss(m, V).detach()) for m in M], [score(m, TEST)["field"] for m in M]; n = sum(p.numel() for p in M[0].parameters() if p.requires_grad); print(f"{how:17} | {' '.join(f'{x:.3f}' for x in L)}  mean {np.mean(L):.3f}      | {' '.join(f'{x:.0%}' for x in F)}  mean {np.mean(F):.1%}  | {n:,}", flush=True)
