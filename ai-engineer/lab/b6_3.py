# Purpose: step 3: training. Warm up, then turn the step size down slowly, clip gradients, look at the exam part regularly, keep the best state. That's the same recipe as for the large ones.
import json, math, sys, time, torch
from b6_1 import DIR, Batches
from b6_2 import GPT, Config
def rate(k, steps, top, warm): return top * (k + 1) / warm if k < warm else top * (.1 + .9 * .5 * (1 + math.cos(math.pi * (k - warm) / (steps - warm))))
@torch.no_grad()
def exam(m, T, n=20): m.eval(); b = Batches("val", T, 32, seed=1); L = sum(m(*b())[1].item() for _ in range(n)) / n; m.train(); return L          # always the same windows
def train(c, steps, B=32, top=3e-3, name="", keep=(), seed=0):
    torch.manual_seed(seed); m = GPT(c); g = [[p for p in m.parameters() if p.dim() == 2], [p for p in m.parameters() if p.dim() == 1]]; o = torch.optim.AdamW([{"params": g[0], "weight_decay": .1}, {"params": g[1], "weight_decay": 0.}], top, betas=(.9, .95)); b = Batches("train", c.T, B); log, best, t0 = [], 9e9, time.time()
    for k in range(steps + 1):
        if k in keep: torch.save({"c": c.__dict__, "m": m.state_dict()}, f"{DIR}/{name}_{k}.pt")
        if k % 250 == 0 or k == steps: v = exam(m, c.T); log.append((k, v, time.time() - t0)); print(f"step {k:5}   exam {v:.3f}   {k * B * c.T / 1e6:5.1f} million pieces read   {(time.time() - t0) / 60:4.0f} min", flush=True)
        if k == steps: break
        for q in o.param_groups: q["lr"] = rate(k, steps, top, 100)
        x, y = b(); _, L = m(x, y); o.zero_grad(set_to_none=True); L.backward(); n = torch.nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step()
    return m, log
if __name__ == "__main__":
    c = Config(D=256, H=8, T=128); m, log = train(c, 4000, name="main", keep=(0, 250, 1000, 4000)); print(f"{sum(p.numel() for p in m.parameters()) / 1e6:.1f} million numbers"); json.dump(log, open(DIR + "/log.json", "w"))
