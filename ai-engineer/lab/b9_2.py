# Purpose: freeze the base: wrap the small GPT from B6, switch off learning for everything except A and B, and check that gradients only arrive where they should. Then count what that saves.
import torch
from b8_1 import load
from b9_1 import wrap

m = wrap(load("main_4000"), r=4)
for n, p in m.named_parameters(): p.requires_grad = n.endswith((".A", ".B"))          # everything else stays exactly as trained
learn = [p for p in m.parameters() if p.requires_grad]; total = sum(p.numel() for p in m.parameters())
print(f"numbers in the model: {total:,}; learning: {sum(p.numel() for p in learn):,} ({sum(p.numel() for p in learn) / total:.1%}) in {len(learn)} small matrices")

x = torch.randint(0, 2048, (4, 64)); y = torch.randint(0, 2048, (4, 64)); m.train(); m(x, y)[1].backward()
print(f"gradients arrived at: {sum(p.grad is not None for p in learn)} of {len(learn)} A and B; at frozen weights: {sum(p.grad is not None for n, p in m.named_parameters() if not p.requires_grad)}")
print(f"B starts at zero, so only B gets a gradient at step 1: A {sum(float(p.grad.abs().sum()) > 0 for n, p in m.named_parameters() if n.endswith('.A'))} of 12, B {sum(float(p.grad.abs().sum()) > 0 for n, p in m.named_parameters() if n.endswith('.B'))} of 12")

for name, n in (("full fine-tuning", total), ("LoRA rank 4", sum(p.numel() for p in learn))):
    print(f"{name:17}: weights {total * 4 / 2**20:5.1f} MB + gradients {n * 4 / 2**20:5.2f} MB + AdamW's two memories {n * 8 / 2**20:5.2f} MB")
N, share = 7e9, .005                      # a 7-billion model in 16 bits, LoRA learning 0.5% of its size; AdamW keeps two 32-bit memories
print(f"the same rule for 7 billion: full {N * (2 + 2 + 8) / 1e9:.0f} GB; LoRA {N * 2 / 1e9:.0f} GB + {N * share * (2 + 2 + 8) / 1e9:.2f} GB (before activations)")
