# Purpose: an answer takes five and a half seconds. Where do they go? 20,000 questions through eight steps: which share does each one have, and which ones make the slowest answers slow?
import numpy as np
from steps import STEP, draw
if __name__ == "__main__":
    r = np.random.default_rng(0); T = {k: draw(k, r, 20000) for k in STEP}; A = sum(T.values()); slow = A >= np.quantile(A, .95); print("step              | middle | slowest 5% | share of the time | extra in the slowest answers")
    for k, x in T.items(): print(f"{k:17} | {np.median(x) * 1000:4.0f} ms | {np.quantile(x, .95) * 1000:7.0f} ms | {x.sum() / A.sum():17.0%} | {(x[slow].mean() - x.mean()) * 1000:+5.0f} ms")
    f = A - T["write 250 tokens"] - T["check output"]; print(f"\nwhole answer: middle {np.median(A):.1f} s, slowest 5% {np.quantile(A, .95):.1f} s; all the “slowest 5%” added up would be {sum(np.quantile(x, .95) for x in T.values()):.1f} s: that's not how you calculate it\nuntil the first word: middle {np.median(f):.1f} s, slowest 5% {np.quantile(f, .95):.1f} s")
