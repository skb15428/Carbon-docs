# ads.py: an invented ad network: 14 days, 2 million shown ads, about 2 clicks in 100. All the model gets are names: which person, which ad, which page … and new names every day. Because we made it up we know the true click probability of each one.
import numpy as np, os, zlib
FIELDS = ["person", "ad", "advertiser", "page", "subject", "city", "device", "hour", "person × subject", "page × subject", "person × ad", "ad × device"]
class Net:
    def __init__(s, n=2_000_000, days=14, seed=0, persons=250_000, ads=5000, pages=4000):
        r = s.r = np.random.default_rng(seed); z = lambda k, a: (lambda w: w / w.sum())(1 / np.arange(1, k + 1) ** a); d = 6; s.n, s.days = n, days
        s.t = np.sort(r.random(n)) * days; s.u = r.choice(persons, n, p=z(persons, .75)); s.g = r.choice(pages, n, p=z(pages, .9)); s.sub_of = r.integers(40, size=ads); s.adv = r.integers(900, size=ads); s.born = r.uniform(-8, days, ads); pop = np.exp(r.normal(0, 1.2, ads)); s.a = np.zeros(n, int)
        for h in range(days * 4): I = (s.t >= h / 4) & (s.t < (h + 1) / 4); live = (s.born <= h / 4) & (h / 4 < s.born + 8); w = pop * live; s.a[I] = r.choice(ads, I.sum(), p=w / w.sum())
        s.U = r.normal(size=(persons, d)); s.S = r.normal(size=(40, d)); s.P = r.normal(size=(pages, d)) * .6; s.qa = r.normal(0, .6, ads); s.qp = r.normal(0, .4, pages); s.city, s.dev = r.integers(300, size=persons), r.integers(4, size=persons); s.level = r.normal(0, .5, persons); s.trend = r.normal(0, .09, (40, days + 1)).cumsum(1)          # moods change: some subjects become more popular from day to day
        s.p = s.prob(s.u, s.a, s.g, s.t); s.y = (r.random(n) < s.p).astype(np.float32)
    def prob(s, u, a, g, t): k = s.sub_of[a]; x = -4.7 + .42 * (s.U[u] * s.S[k]).sum(-1) + .3 * (s.P[g] * s.S[k]).sum(-1) + s.qa[a] + s.qp[g] + s.level[u] + s.trend[k, np.asarray(t).astype(int)] + .25 * np.cos((np.asarray(t) % 1 - .85) * 2 * np.pi); return 1 / (1 + np.exp(-x))
    def names(s, u, a, g, t): k = s.sub_of[a]; h = (np.asarray(t) * 24).astype(int) % 24; return np.stack([u, a, s.adv[a], g, k, s.city[u], s.dev[u], h, u * 40 + k, g * 40 + k, u * 5000 + a, a * 4 + s.dev[u]], -1).astype(np.int64)
def buckets(X, bits, seed=0): x = (X.astype(np.uint64) + np.arange(1, X.shape[1] + 1, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15) + np.uint64(seed * 7919)); x ^= x >> np.uint64(31); x *= np.uint64(0xBF58476D1CE4E5B9); x ^= x >> np.uint64(29); return (x & np.uint64((1 << bits) - 1)).astype(np.int64)          # every (field, name) → one of 2^bits drawers
class FTRL:          # one weight per drawer; drawers that are seen often learn more carefully; what brings nothing stays exactly 0
    def __init__(s, bits=22, a=.08, b=1., l1=.6, l2=1.): s.z, s.n, s.a, s.b, s.l1, s.l2 = np.zeros(1 << bits), np.zeros(1 << bits), a, b, l1, l2
    def w(s, I): z, n = s.z[I], s.n[I]; return np.where(np.abs(z) <= s.l1, 0, -(z - np.sign(z) * s.l1) / ((s.b + np.sqrt(n)) / s.a + s.l2))
    def guess(s, I): return 1 / (1 + np.exp(-np.clip(s.w(I).sum(-1), -30, 30)))
    def learn(s, I, y, k=1.):
        w = s.w(I); p = 1 / (1 + np.exp(-np.clip(w.sum(-1), -30, 30))); g = np.repeat(((p - y) * k)[:, None], I.shape[1], 1); n = s.n[I]; sg = (np.sqrt(n + g * g) - np.sqrt(n)) / s.a; np.add.at(s.z, I, g - sg * w); np.add.at(s.n, I, g * g); return p
def ne(y, p, base=None): p = np.clip(p, 1e-6, 1 - 1e-6); b = np.mean(y) if base is None else base; return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)) / -(b * np.log(b) + (1 - b) * np.log(1 - b))          # 1 = as good as always guessing the average; smaller is better
def run(net, I, m, lo=0., hi=99., step=512, k=None):          # first guess, then learn: every impression is exam and lesson
    out = np.zeros(net.n); J = np.where((net.t >= lo) & (net.t < hi))[0]
    for a in range(0, len(J), step): j = J[a:a + step]; out[j] = m.learn(I[j], net.y[j], 1. if k is None else k[j])
    return out
