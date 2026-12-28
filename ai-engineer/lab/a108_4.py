# Purpose: when is it worth it at a provider? Storing costs a bit more than reading (1.25 ×), reading from the cache a tenth. The cache only lives for a while (here 5 minutes, extended with each use; or 1 hour at 2 ×). From which rhythm on do you save, and when do you pay extra?
import numpy as np
FRESH, READ = 80., 8.          # ₹ per million tokens
def cost(gap, life, write, tokens=20_000, n=2000, seed=0):          # requests at random with `gap` seconds in between; price of the common beginning per request, in paise
    r = np.random.default_rng(seed); t = np.cumsum(r.exponential(gap, n)); alive, s = -1., 0.
    for x in t: s += READ if x < alive else FRESH * write; alive = x + life
    return s / n * tokens / 1e6 * 100
if __name__ == "__main__":
    print(f"beginning of 20,000 tokens, without a cache {FRESH * 20_000 / 1e6 * 100:.0f} paise per request\none request every | 5 minutes (write 1.25 ×) | 1 hour (write 2 ×)")
    for g, n in ((10, "10 s"), (60, "1 min"), (180, "3 min"), (420, "7 min"), (900, "15 min"), (3600, "1 h"), (4 * 3600, "4 h")): print(f"{n:17} | {cost(g, 300, 1.25):17.0f} paise | {cost(g, 3600, 2.):.0f} paise")
    print("\nbreak-even by hand: writing once and reading k times: 1.25 + 0.1 k against 1 + k → worth it from k = 1 on; with the 1-hour one: 2 + 0.1 k → from k = 2 on (", " ".join(f"k={k}: {1.25 + .1 * k:.2f}/{2 + .1 * k:.1f} vs {1 + k}" for k in (1, 2, 3)), ")")
    big, n, wait = 20_000, 40, 2.; print(f"\n{n} requests at the same moment with an empty cache: all of them write: {n * big * FRESH * 1.25 / 1e6:.0f} ₹; send one first, the others 2 s later: {(big * FRESH * 1.25 + (n - 1) * big * READ) / 1e6:.1f} ₹")
