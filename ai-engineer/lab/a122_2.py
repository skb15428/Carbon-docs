# Purpose: the bill has gone up by half since last week. Who's behind it? 60,000 log lines: what do the most expensive 5% cost, and which column explains the rise? Then take the rise apart into its factors.
import numpy as np
from collections import defaultdict
APP, SHARE = ["chat", "search", "mail", "report"], [.60, .25, .12, .03]; IN, OUT = dict(chat=3000, search=1800, mail=2500, report=30000), dict(chat=220, search=120, mail=300, report=2500)
def week(k, n=30000, seed=0):
    r = np.random.default_rng(seed + k); a = r.choice(4, n, p=SHARE); u = np.minimum(r.zipf(1.7, n), 2000); v = r.random(n) < (.5 if k else 0.); inp = np.array([IN[APP[x]] for x in a]) * r.lognormal(0, .5, n); out = np.array([OUT[APP[x]] for x in a]) * r.lognormal(0, .5, n)
    inp = np.where((a == 0) & v, inp * 3.4, inp)          # the mistake: since Tuesday the new chat version has been sending the whole conversation instead of the last six messages
    return dict(app=np.array(APP)[a], user=u, version=np.where(v & (a == 0), "chat-v8", np.where(a == 0, "chat-v7", "other")), inp=inp, out=out, rs=(inp * 80 + out * 400) / 1e6)
def by(W, col): d = defaultdict(float); [d.__setitem__(k, d[k] + r) for k, r in zip(W[col], W["rs"])]; return d
if __name__ == "__main__":
    A, B = week(0), week(1); s = np.sort(B["rs"])[::-1]; print(f"last week ₹{A['rs'].sum():,.0f}, this week ₹{B['rs'].sum():,.0f} ({B['rs'].sum() / A['rs'].sum() - 1:+.0%}), as many questions as before\nthe dearest 5% of the questions: {s[:1500].sum() / s.sum():.0%} of the cost, the dearest 1%: {s[:300].sum() / s.sum():.0%}")
    for c in ("app", "version"): a, b = by(A, c), by(B, c); print(f"\nby {c:8} | last week | this week | change"); [print(f"{str(k):11} | {a.get(k, 0):9,.0f} | {b[k]:9,.0f} | {b[k] - a.get(k, 0):+,.0f}") for k in sorted(b, key=lambda k: -(b[k] - a.get(k, 0)))[:4]]
    m = lambda W, k: W[k][W["app"] == "chat"].mean(); print(f"\nchat, per question: read {m(A, 'inp'):,.0f} → {m(B, 'inp'):,.0f} tokens, written {m(A, 'out'):.0f} → {m(B, 'out'):.0f}; version 8 alone reads {B['inp'][B['version'] == 'chat-v8'].mean():,.0f}")
