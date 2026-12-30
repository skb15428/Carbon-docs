# Purpose: why sixteen steps aren't just sixteen steps. Real weights of a real model (33 million) rounded with even steps and with NF4, in groups of 64; then the bookkeeping for the scales, with and without double quantization.
import torch
from nf4 import EVEN, NF4, bits, squeeze
from quant import Bert, shop_test
if __name__ == "__main__":
    m = Bert(); W = list(m.W.values()); allw = torch.cat([w.reshape(-1) for w in W]); s = allw / torch.cat([(lambda v: v.abs().amax(1, keepdim=True).expand_as(v))(w.reshape(-1)[: w.numel() // 64 * 64].view(-1, 64)).reshape(-1) for w in W])
    h = torch.histc(s, 8, -1, 1) / len(s); print("where the weights are, from the smallest (−1) to the largest (+1) of their group:", " ".join(f"{float(x):.0%}" for x in h))
    print("\n                         | average error | same search result vectors | right passage in place 1")
    for n, st, d in (("4 bits, even steps", EVEN, False), ("4 bits, NF4", NF4, False), ("NF4 + double quantization", NF4, True)): Q = {k: squeeze(w, st, 64, d) for k, w in m.W.items()}; e = sum(float((Q[k] - w).pow(2).sum()) for k, w in m.W.items()) / sum(float(w.pow(2).sum()) for w in W); t = shop_test(m, Q); print(f"{n:24} | {e ** .5:13.1%} | {t['same']:26.3f} | {t['first']} of {t['of']}")
    t = shop_test(m); print(f"{'not rounded':24} | {0:13.1%} | {t['same']:26.3f} | {t['first']} of {t['of']}\n\nbits per weight: scales with 32 bits {bits():.3f}, scales with 8 bits {bits(64, True):.3f}; for 70 billion weights {70.6e9 * bits() / 8e9:.1f} GB or {70.6e9 * bits(64, True) / 8e9:.1f} GB: {70.6e9 * (bits() - bits(64, True)) / 8e9:.1f} GB saved")
