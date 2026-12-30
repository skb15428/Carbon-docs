# Purpose: the three knobs of LoRA. Rank (how thin?), alpha (how loud?) and the place (which tables get one?). Each time the same 1,600 examples and 400 steps. And one thing that surprises: a thicker one needs a smaller learning rate.
from tune import TEST, keep, loss, make, score, tuned
LR = 1e-2
def run(name, lr=LR, **kw): m = keep(name, lambda: tuned(lr=lr, how="lora", **kw)); s = score(m, TEST); n = sum(t.A.numel() + t.B.numel() for t in m.tables() if t.A is not None); return f"{n:9,} | {float(loss(m, make(64, 994)).detach()):.3f} | {s['all']:13.0%} | {s['field']:.0%}"
if __name__ == "__main__":
    print("                                  |  learnt   | loss  | tickets right | fields")
    for r in (1, 2, 4, 8, 16, 32): print(f"rank {r:2}, learning rate 0.01         | {run('lora-lr0.01' if r == 8 else f'lora-r{r}', rank=r)}", flush=True)
    for r in (8, 16, 32, 64): print(f"rank {r:2}, learning rate 0.003        | {run('lora-lr0.003' if r == 8 else f'lora-r{r}-lr0.003', .003, rank=r)}", flush=True)
    print(f"{'for comparison: all weights':33} | {sum(p.numel() for p in keep('full-1600', tuned).parameters()):9,} |       | {score(keep('full-1600', tuned), TEST)['all']:13.0%} | {score(keep('full-1600', tuned), TEST)['field']:.0%}\n")
    for n, name, kw in (("only attention (q, k, v, o), rank 16", "lora-att", dict(rank=16, names=("q", "k", "v", "o"))), ("only the middle part (up, down), r. 13", "lora-mlp", dict(rank=13, names=("up", "down"))), ("only q and v, rank 32", "lora-qv", dict(rank=32, names=("q", "v")))): print(f"{n:33} | {run(name, **kw)}", flush=True)
    print(); [print(f"rank 8, alpha {a:3} (× {a / 8:g}){'':10} | {run('lora-lr0.01' if a == 16 else f'lora-a{a}', rank=8, alpha=a)}", flush=True) for a in (2, 16, 128)]
