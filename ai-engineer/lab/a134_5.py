# Purpose: calculating with 16 instead of 32 bits. Which numbers disappear? Why do gradients have to be made larger first with fp16 and not with bf16? And why are the weights still kept with 32 bits?
import torch, torch.nn.functional as F
from tune import CTX, Net, corpus
x = corpus()[1]; B = torch.stack([x[i * 200:i * 200 + CTX + 1] for i in range(16)]); loss = lambda m: F.cross_entropy(m(B[:, :-1]).flatten(0, 1).float(), B[:, 1:].flatten())
if __name__ == "__main__":
    print("format | smallest number | largest   | next number after 1"); [print(f"{n:6} | {torch.finfo(t).smallest_normal * (torch.finfo(t).eps if t == torch.float16 else 1):.0e}           | {torch.finfo(t).max:.1e} | 1 + {torch.finfo(t).eps:.5f}") for n, t in (("fp32", torch.float32), ("fp16", torch.float16), ("bf16", torch.bfloat16))]
    m = Net(); loss(m).backward(); g = torch.cat([p.grad.flatten() for p in m.parameters()]); g = g[g != 0]; small = g / 128          # as with a loss averaged over far more tokens and layers
    print(f"\ngradients of our model ÷ 128, how many become exactly 0?  fp16 {float((small.half() == 0).float().mean()):.1%} | fp16, first × 1,024: {float(((small * 1024).half() == 0).float().mean()):.2%} | bf16 {float((small.bfloat16() == 0).float().mean()):.2%}")
    w = torch.cat([p.detach().flatten() for p in m.parameters()]); step = 1e-4 * torch.sign(torch.randn(len(w), generator=torch.Generator().manual_seed(0)))          # Adam's steps are about as large as the learning rate
    print("a step of 0.0001: how many weights don't move at all?  " + " | ".join(f"{n} {float((w.to(t) + step.to(t) == w.to(t)).float().mean()):.0%}" for n, t in (("fp32", torch.float32), ("fp16", torch.float16), ("bf16", torch.bfloat16))))
    a = float(loss(m).detach())
    with torch.autocast("cpu", dtype=torch.bfloat16): b = float(loss(m).detach())
    print(f"\nthe loss with 32 bits {a:.4f}, calculated with bf16 and weights in fp32 {b:.4f}\nmemory for 8 billion weights: fp32 weights + bf16 calculation: notes and communication half as large, tables multiplied 2 to 4 times as fast on a graphics card")
