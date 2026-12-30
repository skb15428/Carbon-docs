# Purpose: solution to the exercise: one class for looking at yourself and at another text (cross-attention), with filler words of any length, checked against PyTorch, and gradients without nan even if a row may look at nothing.
import torch
from torch import nn; from torch.nn import functional as F
from b4_2 import join, split
class Attention(nn.Module):
    def __init__(s, D, H, D_other=None): super().__init__(); assert D % H == 0; s.H = H; s.q, s.k, s.v, s.o = nn.Linear(D, D), nn.Linear(D_other or D, D), nn.Linear(D_other or D, D), nn.Linear(D, D)
    def forward(s, x, other=None, real=None, causal=False):          # real: (B, S), True = a real word of the text that's looked at
        c = x if other is None else other; q, k, v = split(s.q(x), s.H), split(s.k(c), s.H), split(s.v(c), s.H); S = q @ k.transpose(-2, -1) * k.shape[-1] ** -.5; M = torch.ones(S.shape[-2:], dtype=torch.bool, device=x.device)
        if causal: assert other is None; M = M.tril()
        M = M[None, None] if real is None else M & real[:, None, None]; none = ~M.any(-1, keepdim=True); w = S.masked_fill(~(M | none), float("-inf")).softmax(-1).masked_fill(none, 0.)          # a row that may look at nothing: 0 instead of nan
        return s.o(join(w @ v))
if __name__ == "__main__":
    torch.manual_seed(0); D, H = 64, 4; m = Attention(D, H, 48); t = nn.MultiheadAttention(D, H, kdim=48, vdim=48, batch_first=True); t.q_proj_weight.data, t.k_proj_weight.data, t.v_proj_weight.data = m.q.weight.data, m.k.weight.data, m.v.weight.data; t.in_proj_bias.data = torch.cat([m.q.bias, m.k.bias, m.v.bias]).data; t.out_proj.load_state_dict(m.o.state_dict())
    x, c = torch.randn(5, 7, D), torch.randn(5, 11, 48); real = torch.arange(11)[None] < torch.tensor([11, 3, 7, 1, 9])[:, None]; e = (m(x, c, real) - t(x, c, c, key_padding_mask=~real, need_weights=False)[0]).abs().max().item(); print(f"looking at another text, five lengths: difference to PyTorch {e:.0e}"); assert e < 1e-5
    d = c.clone(); d[~real] = 1e3; assert torch.allclose(m(x, c, real), m(x, d, real)); a = Attention(D, H); y = a(x, causal=True); z = x.clone(); z[:, 4:] = 0; assert torch.allclose(a(z, causal=True)[:, :4], y[:, :4], atol=1e-5)
    left = torch.ones(5, 7, dtype=torch.bool); left[:, :2] = False; out = a(x, real=left, causal=True); out.sum().backward(); assert torch.isfinite(out).all() and all(torch.isfinite(p.grad).all() for p in a.parameters()); print("filler on the left: the first row may look at nothing: no nan, neither forward nor back"); print("everything right")
