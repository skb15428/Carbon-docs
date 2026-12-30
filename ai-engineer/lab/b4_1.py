# Purpose: step 1: attention for one head, eight lines. Who looks at whom, why the scores are divided by √d, and the test that nobody can see into the future.
import math, torch
def attention(q, k, v, mask=None):          # q, k, v: (…, T, d); mask: True = may be looked at
    s = q @ k.transpose(-2, -1) / math.sqrt(q.shape[-1])          # (…, T, T): how well does my question fit your label?
    if mask is not None: s = s.masked_fill(~mask, float("-inf"))          # before the softmax: −∞ becomes exactly 0 %
    w = s.softmax(-1); return w @ v, w          # each row adds up to 1; the answer's a mixture of the contents
def causal(T): return torch.ones(T, T, dtype=torch.bool).tril()
if __name__ == "__main__":
    torch.manual_seed(0); x = torch.randn(5, 16); y, w = attention(x, x, x, causal(5)); print("who looks at whom, in % (row = the one asking):"); [print("   " + " ".join(f"{p * 100:4.0f}" for p in r)) for r in w]
    print("\nspread of the scores, and how much the strongest one gets (T = 64, random numbers):")
    for d in (4, 64, 1024): q, k = torch.randn(2000, 64, d)[:1], torch.randn(1, 64, d); s = q @ k.transpose(-2, -1); print(f"   d = {d:5}: spread {s.std():5.1f}, strongest {s.softmax(-1).max(-1)[0].mean():4.0%}   divided by √d: spread {(s / d ** .5).std():.1f}, strongest {(s / d ** .5).softmax(-1).max(-1)[0].mean():.0%}")
    z = x.clone(); z[3:] = 99.; a, b = attention(x, x, x, causal(5))[0], attention(z, z, z, causal(5))[0]; print(f"\nwords 4 and 5 replaced: words 1 to 3 changed? {not torch.equal(a[:3], b[:3])}; without the mask? {not torch.equal(attention(x, x, x)[0][:3], attention(z, z, z)[0][:3])}")
    q = x.clone().requires_grad_(); s = (q @ q.T); print("how much still flows back through a softmax with d = 1024: undivided", end=" ")
    for scale in (1., 1024 ** .5): k = torch.randn(64, 1024); q = torch.randn(1, 1024, requires_grad=True); ((q @ k.T / scale).softmax(-1) @ torch.randn(64)).sum().backward(); print(f"{q.grad.norm().item() * scale:.0e}", end=", divided " if scale == 1 else "\n")
