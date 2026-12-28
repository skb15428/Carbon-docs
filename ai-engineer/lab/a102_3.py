# Purpose: counting FLOPs. How many calculations does a language model need for one token, by hand and by formula? Then checked with a real transformer layer in PyTorch, and with the clock: how much of the theoretical speed is reached?
import time, torch, torch.nn as nn
torch.set_num_threads(2)
def per_token(d, layers, heads, kv, ff, vocab, seen=1000):          # weights: 2 calculations each (times and plus); attention: compare with every token seen so far
    h = d // heads; weights = layers * (d * d + 2 * d * kv * h + d * d + 3 * d * ff) + d * vocab; return 2 * weights, layers * 2 * 2 * seen * heads * h
MODELS = {"Qwen3 0.6B": (1024, 28, 16, 8, 3072, 151936), "Llama 3.1 8B": (4096, 32, 32, 8, 14336, 128256), "Llama 3.1 70B": (8192, 80, 64, 8, 28672, 128256)}
class Layer(nn.Module):
    def __init__(s, d, heads, kv, ff): super().__init__(); s.h, s.kv, s.w = heads, kv, d // heads; s.q, s.k, s.v, s.o = nn.Linear(d, d, False), nn.Linear(d, kv * s.w, False), nn.Linear(d, kv * s.w, False), nn.Linear(d, d, False); s.a, s.b, s.c = nn.Linear(d, ff, False), nn.Linear(d, ff, False), nn.Linear(ff, d, False)
    def forward(s, x): b, n, d = x.shape; f = lambda m, h: m(x).view(b, n, h, s.w).transpose(1, 2); q, k, v = f(s.q, s.h), f(s.k, s.kv).repeat_interleave(s.h // s.kv, 1), f(s.v, s.kv).repeat_interleave(s.h // s.kv, 1); x = x + s.o((torch.softmax(q @ k.transpose(-1, -2) / s.w ** .5, -1) @ v).transpose(1, 2).reshape(b, n, d)); return x + s.c(nn.functional.silu(s.a(x)) * s.b(x))
if __name__ == "__main__":
    print(f"{'model':14} | weights  | calculations per token (weights + attention over 1,000 tokens) | reading 1,000 tokens")
    for n, m in MODELS.items(): w, a = per_token(*m); print(f"{n:14} | {w / 2e9:5.1f} bn | {w / 1e9:6.1f} + {a / 1e9:4.1f} billion | {(w + a / 2) * 1000 / 1e12:,.0f} trillion")
    print("rule of thumb: 2 × number of weights. 70 billion weights → 140 billion calculations for one token")
    from torch.utils.flop_counter import FlopCounterMode; d, h, k, ff, T = 1024, 16, 8, 3072, 256; L = Layer(d, h, k, ff); x = torch.randn(1, T, d)
    with torch.no_grad(), FlopCounterMode(display=False) as c: L(x)
    mine = 2 * T * (2 * d * d + 2 * d * k * (d // h) + 3 * d * ff) + 2 * 2 * T * T * d; print(f"\none layer, {T} tokens: counted by PyTorch {c.get_total_flops() / 1e9:.2f} billion, by hand {mine / 1e9:.2f} billion")
    with torch.no_grad(): L(x); t = time.perf_counter(); [L(x) for _ in range(5)]; s = mine * 5 / (time.perf_counter() - t); X = torch.randn(1500, 1500); X @ X; t = time.perf_counter(); [X @ X for _ in range(5)]; top = 2 * 1500 ** 3 * 5 / (time.perf_counter() - t)
    print(f"reached {s / 1e9:.0f} billion a second of {top / 1e9:.0f} with a plain table multiplication = {s / top:.0%}")
    w, a = per_token(*MODELS["Llama 3.1 70B"]); print(f"\n70B model, reading 1,000 tokens on 8 × H100 (FP8, 1,979 trillion each, 50% reached): {(w + a / 2) * 1000 / (8 * 1979e12 * .5) * 1000:.0f} ms")
