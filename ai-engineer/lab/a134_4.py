# Purpose: throw notes away and calculate them again when they're needed (checkpointing). Measured on a stack of 24 layers: how much memory does it save, how much time does it cost, and where's the best compromise?
import math, time, torch, torch.nn as nn, torch.nn.functional as F
from torch.utils.checkpoint import checkpoint
torch.set_num_threads(1); torch.manual_seed(0); D, L = 256, 24
class Layer(nn.Module):
    def __init__(s): super().__init__(); s.n, s.a, s.b = nn.LayerNorm(D), nn.Linear(D, 4 * D), nn.Linear(4 * D, D)
    def forward(s, x): return x + s.b(F.gelu(s.a(s.n(x))))
N = nn.ModuleList(Layer() for _ in range(L)); X = torch.randn(8, 128, D)
def run(every):          # every: so many layers form a block of which only the entrance is kept (0 = keep everything)
    now = most = 0; own = {p.untyped_storage().data_ptr() for p in N.parameters()}; live = {}
    def put(t): k = t.untyped_storage(); live[k.data_ptr()] = k.nbytes() if k.data_ptr() not in own else 0; nonlocal most; most = max(most, sum(live.values())); return t
    def get(t): return t
    seq = lambda i, j: (lambda x: [x := l(x) for l in N[i:j]][-1]); x = X.clone().requires_grad_(); t = time.time(); ends = 0
    if every:
        for i in range(0, L, every): ends += x.untyped_storage().nbytes(); x = checkpoint(seq(i, i + every), x, use_reentrant=False)
        t1 = time.time(); x.pow(2).mean().backward(); t = time.time() - t; live.clear(); most = 0
        with torch.autograd.graph.saved_tensors_hooks(put, get): seq(0, every)(X.clone().requires_grad_())
        return (ends + most) / 1e6, t
    x.pow(2) if False else None
    with torch.autograd.graph.saved_tensors_hooks(put, get): y = seq(0, L)(x)
    y.pow(2).mean().backward(); return most / 1e6, time.time() - t
def best(K, rounds=12): R = {k: [] for k in K}; [R[k].append(run(k)) for _ in range(rounds) for k in K]; return {k: (v[0][0], min(t for _, t in v)) for k, v in R.items()}          # taking turns, the best of 12: fewer disturbances
if __name__ == "__main__":
    M = best((0, 1, 2, 4, 6, 12)); m0, t0 = M[0]; print(f"{L} layers | notes in MB | share | time per step\nkeep everything       | {m0:6.0f} | 100% | {t0 * 1000:.0f} ms")
    for k in (1, 2, 4, 6, 12): m, t = M[k]; print(f"blocks of {k:2} layers   | {m:6.0f} | {m / m0:4.0%} | {t * 1000:.0f} ms ({t / t0 - 1:+.0%})")
    print(f"\nrule: blocks of √{L} ≈ {math.sqrt(L):.0f} layers; whole libraries simply take 1 layer per block")
