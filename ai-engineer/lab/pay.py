# pay.py: an invented payment network: 6,000 cards, 900 shops, 60 days. People pay the way they usually do, and now and then somebody else has their card. Three kinds of thieves: 1 a stolen card is emptied quickly, 2 small test payments with many cards from one device, 3 an account that's taken over and used patiently.
import numpy as np, os
from collections import defaultdict, deque
D = 86400; TILL = 500_000; NAMES = ["amount against his usual", "amount", "payments 10 min", "payments 1 h", "payments 24 h", "₹ 24 h against usual", "new shop for him", "new device", "city new for him", "km/h since then", "cards on this device 1 h", "small ones in this shop 10 min", "unusual hour", "minutes since the last", "card is new here", "at the till"]
def world(seed=0, days=60, cards=6000, shops=900, thieves=(.5, .12, .35)):          # thieves: incidents a day of the three kinds
    r = np.random.default_rng(seed); rate = r.gamma(2, .55, cards); usual = np.exp(r.normal(6.2, .7, cards)); home = r.integers(40, size=cards); fav = r.integers(shops, size=(cards, 12)); hour = r.normal(14.5, 3, cards); L = []
    n = r.poisson(rate * days); c = np.repeat(np.arange(cards), n); m = len(c); day = r.integers(days, size=m); t = (day + ((hour[c] + 3.2 * r.normal(size=m)) % 24) / 24) * D; own = r.random(m)
    L.append(np.c_[t, c, np.where(r.random(m) < .8, fav[c, r.integers(12, size=m)], r.integers(shops, size=m)), usual[c] * np.exp(r.normal(0, .75, m)), np.where(own < .45, TILL, np.where(own < .97, c, 100_000 + c + 10_000 * r.integers(1, 4, m))), np.where(r.random(m) < .96, home[c], r.integers(40, size=m)), np.zeros(m)])
    dev = 900_000
    for kind, a in enumerate(thieves, 1):
        for _ in range(r.poisson(a * days * cards / 6000)):
            dev += 1; t0 = r.random() * days * D; town = r.integers(40)
            if kind == 1: k = 2 + r.poisson(5); c = np.full(k, r.integers(cards)); t = t0 + np.cumsum(r.exponential(400, k)); a_ = usual[c] * np.exp(r.normal(1.3, .6, k)); s = r.integers(shops, size=k)
            elif kind == 2: k = 15 + r.poisson(25); c = r.integers(cards, size=k); t = t0 + np.cumsum(r.exponential(25, k)); a_ = r.uniform(10, 60, k); s = np.full(k, r.integers(shops))
            else: k = 3 + r.poisson(3); c = np.full(k, r.integers(cards)); t = t0 + np.cumsum(r.exponential(.8 * D, k)); a_ = usual[c] * np.exp(r.normal(.8, .5, k)); s = r.integers(shops, size=k); town = home[c[0]]
            L.append(np.c_[t, c, s, a_, np.where(r.random(k) < (.7 if kind == 1 else 0), TILL, dev), np.full(k, town), np.full(k, kind)])          # a stolen card is mostly used in shops, there's no device there to recognise
    X = np.concatenate(L); X = X[X[:, 0] < days * D]; return X[np.argsort(X[:, 0])]          # columns: time, card, shop, amount, device, city, kind (0 = honest)
XY = np.random.default_rng(1).uniform(0, 2500, (40, 2))
def features(X, late=0.):          # late: by how many seconds the counters lag behind. Only the past is used
    H = defaultdict(deque); dev = defaultdict(deque); shop = defaultdict(deque); mean = {}; seen = defaultdict(dict); mine = defaultdict(dict); town = defaultdict(dict); hrs = {}; last = {}; F = np.zeros((len(X), len(NAMES)), np.float32); wait = deque()
    young = lambda B, c, k, t: t - B[c].get(k, t) < 2 * D          # known for less than two days = as good as new
    def learn(t, c, s, a, d, y):
        H[c].append((t, a)); d != TILL and dev[d].append((t, c)); shop[s].append((t, a)); m, n = mean.get(c, (0., 0)); mean[c] = ((m * n + np.log(a)) / (n + 1) if n < 60 else .985 * m + .015 * np.log(a), n + 1); seen[c].setdefault(s, t); mine[c].setdefault(d, t); town[c].setdefault(y, t); h = t / 3600 % 24; hrs[c] = .95 * hrs.get(c, h) + .05 * h; last[c] = (t, y)
    for i, (t, c, s, a, d, y, _) in enumerate(X.tolist()):
        wait.append((t, c, s, a, d, y))
        while wait and wait[0][0] < t - late and wait[0][0] < t: learn(*wait.popleft())
        q = H[c]; 
        while q and q[0][0] < t - D: q.popleft()
        e = dev[d]
        while e and e[0][0] < t - 3600: e.popleft()
        g = shop[s]
        while g and g[0][0] < t - 600: g.popleft()
        m, n = mean.get(c, (np.log(500), 0)); lt, ly = last.get(c, (t - D, y)); km = float(np.hypot(*(XY[int(y)] - XY[int(ly)]))); h = abs(t / 3600 % 24 - hrs.get(c, 14)); F[i] = (np.log(a) - m, np.log(a), sum(x[0] > t - 600 for x in q), sum(x[0] > t - 3600 for x in q), len(q), np.log1p(sum(x[1] for x in q) / np.exp(m)), young(seen, c, s, t), d != TILL and young(mine, c, d, t), young(town, c, y, t), min(3000, km / max(.05, (t - lt) / 3600)), len({x[1] for x in e}) if d != TILL else 0, sum(x[1] < 80 for x in g), min(h, 24 - h), min(9999, (t - lt) / 60), n < 5, d == TILL)
    return F
def load(seed=0, late=0., **k):          # worked out once, then from the disk
    p = f"{os.environ.get('LAB_MODELS', '.')}/cache/pay-{seed}-{late:.0f}-{'-'.join(f'{a}{b}' for a, b in k.items())}.npz"; os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): X = world(seed, **k); np.savez(p, X=X, F=features(X, late))
    z = np.load(p); return z["X"], z["F"]
def caught(y, s, alarms=.001): lim = np.quantile(s[y == 0], 1 - alarms); return (s[y == 1] > lim).mean()          # share of the fraud caught if one honest payment in a thousand is stopped
