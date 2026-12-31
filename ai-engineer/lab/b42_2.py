# Purpose: step 2: a from-scratch coding mock: attention in NumPy, the way a 45-minute round goes. The simplest correct version, checked against PyTorch; the causal mask; the numerical-stability trap with large scores; several heads at once; and the time as the sequence grows, which shows the cost is quadratic.
import time
import numpy as np, torch
def attention_naive(q, k, v, causal=False):                                     # first version: straight from the formula
    s = q @ k.swapaxes(-1, -2) / q.shape[-1] ** 0.5
    if causal: s = np.where(np.tril(np.ones(s.shape[-2:], bool)), s, -np.inf)
    w = np.exp(s); return (w / w.sum(-1, keepdims=True)) @ v
def attention(q, k, v, causal=False):                                           # the fixed version: subtract the row maximum before exp
    s = q @ k.swapaxes(-1, -2) / q.shape[-1] ** 0.5
    if causal: s = np.where(np.tril(np.ones(s.shape[-2:], bool)), s, -np.inf)
    s = s - s.max(-1, keepdims=True); w = np.exp(s); return (w / w.sum(-1, keepdims=True)) @ v
r = np.random.default_rng(0); B, H, T, D = 2, 4, 64, 32; q, k, v = (r.normal(size=(B, H, T, D)) for _ in range(3))
ref = lambda c: torch.nn.functional.scaled_dot_product_attention(*(torch.from_numpy(x) for x in (q, k, v)), is_causal=c).numpy()
print(f"shapes: batch {B}, heads {H}, tokens {T}, head size {D}; reference: torch scaled_dot_product_attention, float64")
for c in (False, True): print(f"  causal={c!s:5}  largest difference from the reference: naive {np.abs(attention_naive(q, k, v, c) - ref(c)).max():.1e}, fixed {np.abs(attention(q, k, v, c) - ref(c)).max():.1e}")
big, k32, v32 = (q * 40).astype(np.float32), k.astype(np.float32), v.astype(np.float32)   # large scores in float32, as with big activations
with np.errstate(over="ignore", invalid="ignore"): n = attention_naive(big, k32, v32)
fx = attention(big, k32, v32); tr = torch.nn.functional.scaled_dot_product_attention(*(torch.from_numpy(x) for x in (big, k32, v32))).numpy()
print(f"large scores in float32 (q × 40, largest score {np.abs(big @ k32.swapaxes(-1, -2) / np.sqrt(D)).max():.0f}): naive gives {np.isnan(n).mean():.0%} NaN; fixed gives {np.isnan(fx).mean():.0%} NaN, largest difference from torch {np.abs(fx - tr).max():.1e}")
x = r.normal(size=(1, 8, 4)); m = attention(x, x, x, causal=True); print(f"causal check: the first token's output equals its own value: {np.allclose(m[0, 0], x[0, 0])}")
print("time as the sequence grows (one head, size 64):")
prev = None
for T in (256, 512, 1024, 2048):
    a = r.normal(size=(T, 64)); s = time.perf_counter()
    for _ in range(3): attention(a, a, a, causal=True)
    ms = (time.perf_counter() - s) / 3 * 1000; print(f"  {T:5} tokens: {ms:7.1f} ms" + (f"   ×{ms / prev:.1f} for twice the tokens" if prev else "") + f"   score matrix {T * T * 8 / 1e6:.1f} MB"); prev = ms
print("say it in the round: O(T²) time and memory for the scores; flash attention computes the same result in tiles without storing them")
