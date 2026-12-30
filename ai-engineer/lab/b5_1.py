# Purpose: step 1: fewer key and value heads. Several question heads share one pair of label and content. What that saves, and how the shared ones are handed out.
import torch
from torch import nn; from torch.nn import functional as F
class GQA(nn.Module):
    def __init__(s, D, H, G): super().__init__(); assert D % H == 0 and H % G == 0, "heads must be divisible by groups"; s.H, s.G, s.d = H, G, D // H; s.q, s.k, s.v, s.o = nn.Linear(D, D, bias=False), nn.Linear(D, G * s.d, bias=False), nn.Linear(D, G * s.d, bias=False), nn.Linear(D, D, bias=False)
    def heads(s, x): B, T, _ = x.shape; return s.q(x).view(B, T, s.H, s.d).transpose(1, 2), s.k(x).view(B, T, s.G, s.d).transpose(1, 2), s.v(x).view(B, T, s.G, s.d).transpose(1, 2)
    def look(s, q, k, v, mask): B, _, T, _ = q.shape; k, v = (t.repeat_interleave(s.H // s.G, 1) for t in (k, v)); return s.o(F.scaled_dot_product_attention(q, k, v, mask).transpose(1, 2).reshape(B, T, -1))          # 1 1 2 2, not 1 2 1 2
    def forward(s, x): T = x.shape[1]; return s.look(*s.heads(x), torch.ones(T, T, dtype=torch.bool).tril())
if __name__ == "__main__":
    k = torch.tensor([10, 20])[None, :, None, None]; print("8 question heads, 2 groups. repeat_interleave:", k.repeat_interleave(4, 1).flatten().tolist(), "| repeat:", k.repeat(1, 4, 1, 1).flatten().tolist())
    torch.manual_seed(0); m = GQA(64, 8, 8); t = nn.MultiheadAttention(64, 8, bias=False, batch_first=True); t.in_proj_weight.data = torch.cat([m.q.weight, m.k.weight, m.v.weight]).data; t.out_proj.weight.data = m.o.weight.data; x = torch.randn(2, 10, 64); print(f"as many groups as heads = ordinary attention: difference {(m(x) - t(x, x, x, attn_mask=~torch.ones(10, 10, dtype=torch.bool).tril(), need_weights=False)[0]).abs().max():.0e}")
    print("\na model like Llama 3 8B: 4,096 numbers, 32 heads, 32 layers, 2 bytes"); D, H, L = 4096, 32, 32
    for G in (32, 8, 1): per = 2 * G * (D // H) * L * 2; print(f"   {G:2} groups: weights per layer {(2 * D * D + 2 * D * G * (D // H)) / 1e6:5.1f} million, cache per word {per / 1024:6.0f} KB, 8,000 words {per * 8000 / 1e9:5.2f} GB, 24 GB are enough for {int(24e9 / (per * 8000)):4} customers")
