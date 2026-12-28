# Purpose: why one request at a time wastes a graphics card. For every token all the weights have to be fetched from memory, whether for one person or for a hundred. So it's worth sharing the trip. Calculated with the simulated server (70B model, 2 × H100), people with 1,000 tokens each.
from gpusim import GPU
g = GPU()
print("people at once | one step   | tokens/s per person | tokens/s together | cost per token (1 = alone)")
base = None
for n in (1, 4, 16, 64, 128, 200):
    d = g.step(0, n, n * 1000); t = n / d; base = base or t
    print(f"{n:14} | {d * 1000:6.1f} ms  | {1 / d:19.0f} | {t:17,.0f} | {base / t:.2f}")
d = g.step(0, 1, 1000); print(f"\nwhere do {d * 1000:.1f} ms for one person go? fetch weights {g.w / g.bw * 1000:.1f} ms, fetch their KV cache {1000 * g.kv / 1000 / g.bw * 1000:.2f} ms, calculate {g.pt / g.flop * 1000:.2f} ms, rest {g.fixed * 1000:.0f} ms")
print(f"calculating power used by one person: {g.pt / g.flop / d:.1%}; by 128: {128 * g.pt / g.flop / g.step(0, 128, 128000):.0%}")
