# Purpose: merge the weights: fold B·A into W, so answering costs nothing extra; check the answers didn't move, and that unmerging gives back the original exactly enough.
import time, torch
from b8_1 import load
from b9_1 import wrap, LoRA

base = load("main_4000"); W0 = {n: p.clone() for n, p in base.named_parameters()}
m = wrap(load("main_4000"), r=4); m.load_state_dict(torch.load("/tmp/gpt/lora_r4.pt"), strict=False); m.eval()   # the rank-4 adapter trained on the shop texts
layers = [l for l in m.modules() if isinstance(l, LoRA)]
x = torch.randint(0, 2048, (8, 128))
with torch.no_grad():
    a = m(x)
    t = time.perf_counter(); [m(x) for _ in range(20)]; t_sep = (time.perf_counter() - t) / 20
    for l in layers: l.merge()
    b = m(x); t = time.perf_counter(); [m(x) for _ in range(20)]; t_mer = (time.perf_counter() - t) / 20
print(f"{len(layers)} layers merged: W ← W + {layers[0].scale:.0f} · B·A")
print(f"largest change in any output score: {(a - b).abs().max():.2e} (the scores themselves are about ±{a.abs().max():.0f})")
print(f"one pass, 8 × 128 pieces: separate {t_sep * 1000:.1f} ms, merged {t_mer * 1000:.1f} ms")
with torch.no_grad():
    for l in layers: l.unmerge()
back = max((p - W0[n.replace(".base", "")]).abs().max().item() for n, p in m.named_parameters() if ".base." in n)
print(f"unmerged again: the original weights are back to within {back:.1e} (rounding of 32-bit numbers)")
