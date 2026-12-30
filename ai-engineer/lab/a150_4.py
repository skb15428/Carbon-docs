# Purpose: how old may a number be? “Orders in the last hour” for spotting fraud, refreshed once a day, every hour, every minute or at once. What does each step find, and what does it cost?
import numpy as np
def day(n=300_000, seed=0):          # payments of a day in minutes; a thief with a stolen card buys 6 to 14 times within half an hour
    r = np.random.default_rng(seed); t = r.integers(0, 1440, n); who = r.integers(0, 120_000, n); bad = np.zeros(n, bool); T, W, B = [t], [who], [bad]
    for c in range(400): k = r.integers(6, 15); s = r.integers(0, 1400); T.append(s + r.integers(0, 30, k)); W.append(np.full(k, 200_000 + c)); B.append(np.ones(k, bool))
    t, w, b = map(np.concatenate, (T, W, B)); i = np.argsort(t, kind="stable"); return t[i], w[i], b[i]
def caught(every, limit=3):          # every: the number is refreshed after so many minutes; a payment is stopped if at least `limit` in the last 60 minutes are known
    t, w, b = day(); last = {}; hit = 0; false = 0
    for x, c, bad in zip(t, w, b):
        L = last.setdefault(c, []); known = (x // every) * every if every else x + 1; k = sum(known - 60 <= u < known for u in L); L.append(x)
        if k >= limit: hit += bad; false += not bad
    return hit / b.sum(), false
if __name__ == "__main__":
    print("refreshed …     | of the thieves' payments stopped | good ones stopped | ₹ a month for the machinery")
    for n, e, cost in (("once a day", 1440, 2_000), ("every hour", 60, 6_000), ("every 10 minutes", 10, 25_000), ("every minute", 1, 70_000), ("at once (stream)", 0, 140_000)): h, f = caught(e); print(f"{n:16}| {h:32.0%} | {f:17} | {cost:,}")
    print("\nand for “will he come back next month?” a number from yesterday is just as good. Freshness is decided per feature, not per company")
