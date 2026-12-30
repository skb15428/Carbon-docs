# Purpose: step 3: the whole module, without nn.MultiheadAttention. Then the weights are copied into PyTorch's own module: both have to say the same. And how large is what?
import torch, time
from torch import nn; from torch.nn import functional as F
from b4_1 import attention, causal
from b4_2 import join, split
class MultiHead(nn.Module):
    def __init__(s, D, H, bias=False): super().__init__(); assert D % H == 0, f"{D} numbers can't be divided among {H} heads"; s.H = H; s.qkv = nn.Linear(D, 3 * D, bias=bias); s.out = nn.Linear(D, D, bias=bias)
    def forward(s, x, mask=None):          # x: (B, T, D)
        q, k, v = (split(t, s.H) for t in s.qkv(x).chunk(3, -1)); y, s.w = attention(q, k, v, mask); return s.out(join(y))          # s.w only for looking at
def like_torch(m, D, H): t = nn.MultiheadAttention(D, H, bias=False, batch_first=True); t.in_proj_weight.data = m.qkv.weight.data.clone(); t.out_proj.weight.data = m.out.weight.data.clone(); return t
if __name__ == "__main__":
    torch.manual_seed(0); D, H = 512, 8; m = MultiHead(D, H); t = like_torch(m, D, H); x = torch.randn(4, 128, D); M = causal(128)
    with torch.no_grad():
        a, b = m(x, M), t(x, x, x, attn_mask=~M, need_weights=False)[0]; print(f"ours against nn.MultiheadAttention: largest difference {(a - b).abs().max():.0e} (attention: there True means FORBIDDEN)"); print(f"numbers to learn: {sum(p.numel() for p in m.parameters()):,} = 4 × {D}², no matter how many heads")
        q, k, v = (split(z, H) for z in m.qkv(x).chunk(3, -1)); f = lambda g: (g(), [(time.perf_counter(), g(), time.perf_counter()) for _ in range(15)])[1]; ms = lambda g: sorted(b - a for a, _, b in f(g))[7] * 1000
        print(f"time for 4 × 128 words: by hand {ms(lambda: attention(q, k, v, M)):.1f} ms, F.scaled_dot_product_attention {ms(lambda: F.scaled_dot_product_attention(q, k, v, is_causal=True)):.1f} ms, same result: {torch.allclose(attention(q, k, v, M)[0], F.scaled_dot_product_attention(q, k, v, is_causal=True), atol=1e-5)}")
        print("\nheads, with the same 512 numbers:"); [print(f"   {h:2} heads with {D // h:3} numbers: scores {4 * h * 128 * 128 * 4 / 1e6:5.1f} MB, {ms(lambda: MultiHead(D, h)(x, M)):.0f} ms") for h in (1, 8, 32)]
        print(f"\nthe scores for one text of 32,000 words, 8 heads, 2 bytes: {32_000 ** 2 * 8 * 2 / 1e9:.0f} GB per layer: that's why finished versions never write the whole table down")
