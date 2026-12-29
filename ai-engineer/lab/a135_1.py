# Purpose: with DDP every card holds everything, eight times the same. ZeRO (in PyTorch: FSDP) shares out Adam's averages, then the gradients, then the weights too. We train the same small model with eight workers in all the stages, compare the result and weigh what each worker holds.
import torch
from tune import Net, batch, make
import torch.nn.functional as F
N, LR, STEPS = 8, 1e-3, 5
torch.set_num_threads(1); flat = lambda ts: torch.cat([t.flatten() for t in ts])
def put(m, v): i = 0; [(p.data.copy_(v[i:i + p.numel()].view_as(p)), globals().__setitem__("_", 0), (i := i + p.numel())) for p in m.parameters()]
def grad(m, b): m.zero_grad(); x, y = batch(b); (F.cross_entropy(m(x).flatten(0, 1), y.flatten(), ignore_index=-100, reduction="sum") / 900).backward(); return flat([p.grad for p in m.parameters()]).double()
def adam(w, g, a, b, t): a.mul_(.9).add_(g, alpha=.1); b.mul_(.999).addcmul_(g, g, value=.001); return w - LR * (a / (1 - .9 ** t)) / ((b / (1 - .999 ** t)).sqrt() + 1e-8)
def train(stage):          # stage 0: everything everywhere; 1: averages shared out; 2: + gradients; 3: + weights
    m = Net(); W = flat([p.detach() for p in m.parameters()]).double(); n = len(W); cut = lambda v: list(v.split(-(-n // N))); w = cut(W.clone()); A, B = [torch.zeros_like(x) for x in w], [torch.zeros_like(x) for x in w]; full_a, full_b = torch.zeros(n).double(), torch.zeros(n).double(); D = make(STEPS * 16, 1); line = 0
    for s in range(STEPS):
        put(m, torch.cat(w)); G = sum(grad(m, D[16 * s + 2 * k:16 * s + 2 * k + 2]) for k in range(N))          # each worker calculates its 2 examples; the sum stands for passing round
        if stage == 0: w = cut(adam(torch.cat(w), G, full_a, full_b, s + 1)); line += 2 * n * (N - 1) / N
        else: w = [adam(x, g, a, b, s + 1) for x, g, a, b in zip(w, cut(G), A, B)]; line += 2 * n * (N - 1) / N + (n * (N - 1) / N if stage == 3 else 0)          # worker k only updates its eighth; then everybody gets the others. Stage 3 collects the weights once more for the way back
    return torch.cat(w), n, line / STEPS / n
def held(stage): return (1 if stage < 3 else 1 / N) * 2 + (1 if stage < 2 else 1 / N) * 2 + (1 if stage < 1 else 1 / N) * 8          # bytes per weight and worker: weights 2, gradients 2, Adam 8
if __name__ == "__main__":
    base = None; print("8 workers                       | bytes per weight, each worker | for 8 billion weights | over the line per step | same result")
    for s, name in enumerate(("DDP: everything 8 times", "ZeRO 1: Adam shared out", "ZeRO 2: + gradients", "ZeRO 3 = FSDP: + weights")): w, n, line = train(s); base = w if base is None else base; print(f"{name:31} | {held(s):29.1f} | {held(s) * 8:18.0f} GB | {line:12.2f} × model   | {float((w - base).abs().max()):.1e}", flush=True)
    print(f"\nwith 64 workers and stage 3: {12 / 64 * 8:.1f} GB each instead of 96 (plus the layer being calculated at the moment and the notes)")
