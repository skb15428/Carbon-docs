# Purpose: 3 million pages a day, and most of them arrive between 8 and 11 in the morning. How many computers does that need? Everybody at once, or the urgent ones first and the rest at night? We play one day in steps of ten minutes.
import numpy as np
STEP = 10; T = np.arange(0, 36 * 60, STEP); hour = T / 60 % 24; wave = np.where(T < 24 * 60, .25 + 3.4 * np.exp(-((hour - 9.5) / 1.3) ** 2) + 1.2 * np.exp(-((hour - 15) / 2.5) ** 2), 0); PAGES = wave / wave.sum() * 3_000_000          # pages that arrive per step
PER = 6 * 60 * STEP          # one computer reads 6 pages a second
def day(n, urgent=.15, lanes=True):          # n computers all day long; returns waiting times in minutes (95% of the pages are quicker)
    q = {"urgent": [], "rest": []}; wait = {"urgent": [], "rest": []}
    for i, t in enumerate(T):
        q["urgent"].append([t, PAGES[i] * urgent]); q["rest"].append([t, PAGES[i] * (1 - urgent)]); room = n * PER
        order = ("urgent", "rest") if lanes else None
        while room > 0:
            L = [k for k in q if q[k] and q[k][0][1] > 0] if lanes else sorted([k for k in q if q[k]], key=lambda k: q[k][0][0])
            if not L: break
            k = L[0] if not lanes else next(k for k in order if k in L); a = q[k][0]; m = min(room, a[1]); a[1] -= m; room -= m; wait[k].append((t - a[0] + STEP, m))
            if a[1] <= 0: q[k].pop(0)
    f = lambda W: next(w for w, c in zip(sorted(w for w, _ in W), np.cumsum([m for _, m in sorted(W)]) / sum(m for _, m in W)) if c >= .95); return f(wait["urgent"]), f(wait["rest"]), sum(x[1] for k in q for x in q[k])
if __name__ == "__main__":
    peak = PAGES.max() / PER; print(f"3 million pages = {3e6 / 86400:.0f} a second on average, {PAGES.max() / STEP / 60:.0f} in the peak\n\ncomputers all day | way            | urgent ones ready within | the rest within | ₹ a day"); L = [(int(np.ceil(peak)), False), (int(np.ceil(3e6 / 86400 / 6 * 1.3)), False), (int(np.ceil(3e6 / 86400 / 6 * 1.3)), True)]
    for n, l in L: u, r, left = day(n, lanes=l); print(f"{n:17} | {'two queues' if l else 'one queue':14} | {u:18.0f} min | {r / 60:12.1f} h | {n * 24 * 28:,.0f}")
    print("\nshare that isn't urgent (contracts for the archive, last year's receipts): 85%. For those the providers' night price counts: half")
