# Purpose: what does the model forget? It could write Python; after the fine-tune it's good at tickets. We measure both, for all weights and for LoRA, and try the usual remedy: mix a few old exercises in with the new ones.
import torch, torch.nn.functional as F
import tune
from tune import CTX, TEST, Net, corpus, keep, make, python_loss, score, tuned
def replay(share, how, lr, steps=400, **kw):          # share: part of every group that's old Python code
    x = corpus()[1]; g = torch.Generator().manual_seed(4); old = tune.loss
    def both(m, pairs): i = torch.randint(0, len(x) - CTX - 1, (8,), generator=g); b = torch.stack([x[j:j + CTX + 1] for j in i]); return (1 - share) * old(m, pairs) + share * F.cross_entropy(m(b[:, :-1]).flatten(0, 1), b[:, 1:].flatten())
    tune.loss = both; m = tuned(steps=steps, lr=lr, how=how, **kw); tune.loss = old; return m
if __name__ == "__main__":
    b = python_loss(Net()); print(f"loss on Python before: {b:.2f}\n\nafter 400 steps on tickets          | tickets: fields right | loss on Python")
    for n, m in (("all weights, 0.001", lambda: keep("full-1600", tuned)), ("all weights, 0.0003", lambda: keep("full-lr0.0003", None)), ("LoRA rank 8, 0.01", lambda: keep("lora-lr0.01", None)), ("LoRA rank 8, 0.003", lambda: keep("lora-lr0.003", None)), ("all weights + a quarter Python", lambda: keep("full-replay", lambda: replay(.25, "full", 1e-3))), ("LoRA + a quarter Python", lambda: keep("lora-replay", lambda: replay(.25, "lora", 1e-2))), ("LoRA rank 64, 0.003", lambda: keep("lora-r64-lr0.003", None)), ("LoRA rank 64 + a quarter Python", lambda: keep("lora64-replay", lambda: replay(.25, "lora", 3e-3, rank=64)))): k = m(); print(f"{n:35} | {score(k, TEST)['field']:21.0%} | {python_loss(k):.2f}", flush=True)
    k = keep("lora-lr0.01", None); [setattr(t, "A", None) for t in k.tables()]; print(f"{'LoRA switched off again':35} | {score(k, TEST)['field']:21.0%} | {python_loss(k):.2f}")
