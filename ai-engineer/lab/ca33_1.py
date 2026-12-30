# Purpose: 700,000 events, 16 break-ins hidden in them. Can you see from a SINGLE event that it belongs to a break-in? How many false alarms does it take until all of them are found?
import numpy as np
from soc import *
if __name__ == "__main__":
    F = load(); k, a, t = F.X[:, 1].astype(int), F.X[:, 4].astype(int), F.X[:, 0]; w = t >= 7 * DAY; print(f"{len(F.E):,} events in two weeks, {(a > 0).sum()} of them belong to {len(F.job)} break-ins = {(a > 0).mean():.4%}\n\nkind        | events a day | how unusual (bits): half under, 1 in 1,000 over | the ones from break-ins, middle")
    for j, n in enumerate(KIND): m = k == j; print(f"{n:12}| {m.sum() / 14:12,.0f} | {np.median(F.odd[m & w]):15.1f}, {np.quantile(F.odd[m & w], .999):6.1f}                     | {np.median(F.odd[m & (a > 0)]):.1f}")
    print("\nalarm for the most unusual single events:\nalarms a day | of 100 alarms are real | break-ins with at least one alarm | of the quiet ones | with at least three alarms")
    I = np.where(w)[0]; o = I[np.argsort(-F.odd[I])]
    for n in (10, 50, 200, 1000, 5000): x = o[:n * 7]; c = np.bincount(a[x], minlength=len(F.job) + 1)[1:]; print(f"{n:12,} | {100 * (a[x] > 0).mean():22.1f} | {(c > 0).sum():18} of {len(F.job)}        | {sum(c[j - 1] > 0 for j in F.job if F.job[j]['quiet']):11} of {sum(g['quiet'] for g in F.job.values())} | {(c >= 3).sum():9} of {len(F.job)}")
    x = o[:1400]; b = Counter(KIND[k[i]] for i in x if a[i] == 0); print("\nwho's behind the false alarms (200 a day)? " + ", ".join(f"{n} {c / sum(b.values()):.0%}" for n, c in b.most_common(4)))
