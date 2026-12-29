# Purpose: four numbers that every AI service shows from the first day: speed, errors, tokens, cost. Calculated from a day's log, with the percentiles that count, and with the comparison that says whether something's odd.
import numpy as np
def log(day, n=8000, sick=False):
    r = np.random.default_rng(day); hour = r.choice(24, n, p=(w := np.array([1, 1, 1, 1, 1, 2, 4, 7, 10, 12, 12, 11, 9, 9, 10, 11, 11, 10, 9, 8, 6, 4, 2, 1.])) / w.sum()); first = r.lognormal(-.6, .35, n); out = r.lognormal(4.9, .5, n); inp = r.lognormal(7.3, .4, n); bad = (r.random(n) < .006).astype(int)
    if sick: k = hour >= 15; first[k] *= 1.9; bad[k] |= r.random(k.sum()) < .035; inp[k] *= 1.6          # since 15:00
    return dict(hour=hour, first=first, total=first + out / 70, inp=inp, out=out, bad=bad)
def view(L, k=slice(None)): p = lambda x, q: np.percentile(x[k], q); c = (L["inp"][k] * 80 + L["out"][k] * 400) / 1e6; return {"first word p50": p(L["first"], 50), "first word p95": p(L["first"], 95), "finished p95": p(L["total"], 95), "errors %": L["bad"][k].mean() * 100, "tokens read": L["inp"][k].mean(), "₹ per answer": c.mean(), "answers": len(c)}
if __name__ == "__main__":
    Y, T = log(1), log(2, sick=True); a, b = view(Y), view(T); print(f"{'':16} | yesterday | today"); [print(f"{k:16} | {a[k]:9,.2f} | {b[k]:,.2f}") for k in a]
    k = T["hour"] >= 15; c = view(T, k); y = view(Y, Y["hour"] >= 15); print(f"\nsince 15:00, compared with the same hours yesterday:"); [print(f"   {x:16} {y[x]:8,.2f} → {c[x]:8,.2f}  {c[x] / y[x] - 1:+.0%}{'  ←' if c[x] / y[x] > 1.25 else ''}") for x in a]; print("the average of the whole day hides it: errors", f"{b['errors %']:.1f}%, since 15:00 {c['errors %']:.1f}%")
