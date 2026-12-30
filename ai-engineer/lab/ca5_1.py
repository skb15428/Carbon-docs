# Purpose: 300 milliseconds from the last key to the grey text. Where do they go, and what does each lever bring? Middle and p95, because a suggestion that comes when he's already typed on is worth nothing.
import numpy as np
r = np.random.default_rng(0); N = 50_000
def g(mid, spread=.35): return mid * np.exp(r.normal(0, spread, N))          # milliseconds, with a tail
def way(pause=75, net=60, context=12, read=2000, cached=0., tokens=30, speed=100, small=False, spec=1.): k = 2.2 if small else 1.; return g(pause, .02) + g(net) + g(context) + g(read * (1 - cached) / (25 * k)) + g(tokens / (speed * k * spec) * 1000, .2)
if __name__ == "__main__":
    print("version                                        | middle | p95    | there within 300 ms"); W = [("large model, far away", dict(net=140)), ("+ data centre in the region", {}), ("+ small model of its own (3 to 7 billion)", dict(small=True)), ("+ notes of the file kept (90% known)", dict(small=True, cached=.9)), ("+ stop at the end of the line (12 tokens)", dict(small=True, cached=.9, tokens=12)), ("+ guess ahead from the file (speculative)", dict(small=True, cached=.9, tokens=12, spec=2.2))]
    for n, k in W: t = way(**k); print(f"{n:46} | {np.median(t):4.0f} ms | {np.percentile(t, 95):4.0f} ms | {(t < 300).mean():.0%}")
