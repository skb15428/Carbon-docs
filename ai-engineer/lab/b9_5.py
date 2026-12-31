# Purpose: check both give the same answer: the same 5 shop questions answered greedily with the adapter kept separate, merged in 32 bits, and merged then stored in 16 bits (bfloat16), as many deployments do.
import torch
from b8_1 import load, tok, show
from b9_1 import wrap, LoRA

@torch.no_grad()
def greedy(m, text, n=25):
    out = tok.encode(text)
    for _ in range(n): out.append(int(m(torch.tensor([out[-128:]]))[0, -1].argmax()))
    return out[len(tok.encode(text)):]
def adapted():
    m = wrap(load("main_4000"), r=4); m.load_state_dict(torch.load("/tmp/gpt/lora_r4.pt"), strict=False); return m.eval()
Q = ["Kitchen appliances can be sent back within", "Refunds are paid", "If the item is damaged", "Pickup of a return", "Gift cards"]
base, sep = load("main_4000"), adapted(); mer = adapted(); [l.merge() for l in mer.modules() if isinstance(l, LoRA)]
half = adapted(); [l.merge() for l in half.modules() if isinstance(l, LoRA)]
with torch.no_grad():
    for p in half.parameters(): p.copy_(p.to(torch.bfloat16).float())          # stored in 16 bits, as a merged model often is
x = torch.tensor([tok.encode(" ".join(Q))])
with torch.no_grad(): d32, d16 = (sep(x) - mer(x)).abs().max().item(), (sep(x) - half(x)).abs().max().item()
A = {k: [greedy(mm, q) for q in Q] for k, mm in (("base", base), ("sep", sep), ("mer", mer), ("half", half))}
print(f"largest score difference from the separate adapter: merged 32-bit {d32:.1e}, merged 16-bit {d16:.1e}")
print(f"same 25 pieces as the separate adapter: merged 32-bit {sum(a == b for a, b in zip(A['sep'], A['mer']))} of 5, merged 16-bit {sum(a == b for a, b in zip(A['sep'], A['half']))} of 5; base model alone {sum(a == b for a, b in zip(A['sep'], A['base']))} of 5")
for q, s_, b_ in zip(Q[:2], A["sep"], A["base"]): print(f"\n{q}…\n  with the adapter: {show(s_)}\n  base model:       {show(b_)}")
