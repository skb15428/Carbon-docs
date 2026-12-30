# Purpose: the setting that decides about everything is the learning rate. The same 1,600 examples and 400 steps with eight learning rates, once for all the weights and once for LoRA; then the size of the groups. Where does it work, where does it fall apart?
import math
from tune import TEST, NEW, keep, loss, make, score, tuned
import torch
if __name__ == "__main__":
    V = make(64, 994); val = lambda m: float(loss(m, V).detach())
    print("learning rate | all weights: loss on new messages, fields right | LoRA rank 8: loss, fields right")
    for lr in (1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2):
        a = keep(f"full-lr{lr}", lambda: tuned(lr=lr)); b = keep(f"lora-lr{lr}", lambda: tuned(lr=lr, how="lora", rank=8)); show = lambda m: f"{val(m):6.3f}  {score(m, TEST)['field']:4.0%}"; print(f"{lr:13g} | {show(a):>47} | {show(b)}", flush=True)
    print("\ngroup size (LoRA, 0.01, always 6,400 examples seen) | steps | loss | fields right")
    for B in (4, 16, 64): m = keep(f"lora-b{B}" if B != 16 else "lora-lr0.01", lambda: tuned(steps=6400 // B, lr=1e-2, how="lora", rank=8, B=B, warm=max(3, 320 // B))); print(f"{B:51} | {6400 // B:5} | {val(m):.3f} | {score(m, TEST)['field']:.0%}", flush=True)
