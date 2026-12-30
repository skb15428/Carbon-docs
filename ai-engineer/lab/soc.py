# soc.py: two invented weeks in a company of 1,200 people: mails, logins, programs, connections, files, uploads: nearly 700,000 events. Plus what's odd but harmless (business trips, new colleagues, updates, administrators, backups), and in the second week 16 hidden break-ins that move from step to step. Only as detailed as defending needs. Used by case study A33.
import numpy as np, os
from collections import Counter, defaultdict
KIND = ["mail", "login", "program", "server", "other PC", "files read", "upload"]; STEP = ["mail with a link", "login from elsewhere", "unknown program", "looks around", "jumps to another PC", "collects files", "sends them out"]; H, DAY = 3600, 86400
class Firm:
    def __init__(s, seed=0, n=1200, days=14, attacks=16, slow=0):
        r = s.r = np.random.default_rng(seed); s.n, s.days = n, days; s.dep = r.integers(12, size=n); s.srv = [r.choice(40, r.integers(3, 6), replace=False) for _ in range(12)]; s.town = r.integers(6, size=n); s.admin = set(r.choice(n, 8, replace=False).tolist()); s.job = {}; E = []; pz = lambda k, a: (lambda w: w / w.sum())(1 / np.arange(1, k + 1) ** a); prog = pz(250, 1.1); own = r.integers(250, size=(n, 4)); send = pz(4000, 1.)
        s.start = np.where(r.random(n) < .03, r.integers(5, days, n), 0); s.trip = {p: (r.integers(days), int(r.integers(6, 60))) for p in np.where(r.random(n) < .12)[0].tolist()}; roll = {int(d): 250 + i for i, d in enumerate(r.choice(days, 5, replace=False))}
        for p in range(n):
            for d in range(s.start[p], days):
                if d % 7 > 4 and r.random() < .85: continue
                t0 = d * DAY + H * r.normal(9, .7); away = p in s.trip and s.trip[p][0] <= d < s.trip[p][0] + 3; T = lambda k: t0 + r.random(k) * 9 * H; k = r.poisson(14)
                E += [(t, 0, p, int(m), 0, 0) for t, m in zip(T(k), r.choice(4000, k, p=send))]; k = 1 + r.poisson(1.5); E += [(t, 1, p, s.trip[p][1] if away else int(s.town[p]), 0, 0) for t in T(k)]; k = r.poisson(12); E += [(t, 2, p, int(own[p, r.integers(4)] if r.random() < .8 else g), 0, 0) for t, g in zip(T(k), r.choice(250, k, p=prog))]
                if d in roll and r.random() < .8: E.append((t0 + r.random() * 6 * H, 2, p, roll[d], 0, 0))
                k = r.poisson(20); E += [(t, 3, p, int(r.choice(s.srv[s.dep[p]]) if r.random() < .985 else r.integers(40)), 0, 0) for t in T(k)]; k = r.poisson(5); E += [(t, 5, p, int(r.choice(s.srv[s.dep[p]])), float(np.exp(r.normal(2, 1))), 0) for t in T(k)]; k = r.poisson(.8); E += [(t, 6, p, int(r.integers(25)), float(np.exp(r.normal(1, 1.2))), 0) for t in T(k)]
                if p in s.admin: E += [(t, 4, p, int(r.integers(n)), 0, 0) for t in T(r.poisson(9))]
                elif r.random() < .01: E.append((t0 + r.random() * 8 * H, 4, p, int(r.integers(n)), 0, 0))
        for a in range(1, attacks + 1):
            v, w = (int(x) for x in r.choice(np.where(s.start == 0)[0], 2, replace=False)); late = a > attacks - slow; t = (7 + r.random() * (1 if late else 5)) * DAY + r.uniform(8, 18) * H; quiet = a % 3 == 0 or late; kind = ["mail", "stolen password", "insider"][a % 4 % 3]; X = []; hop = lambda lo, hi: r.uniform(lo, hi) * H * (14 if late else 3 if quiet else 1); out = int(r.integers(6)) if late else int(r.integers(100, 160)); pr = 300 + a; usual = lambda: int(r.integers(0, 60) if late else r.integers(120, 250))
            if kind == "mail": X.append((t, 0, v, 4000 + a, 0, 0)); t += hop(.1, 3); X.append((t, 2, v, pr, 0, 1)) if not quiet else 0
            if kind != "insider": t += hop(.2, 5); X.append((t, 1, v, out, 0, 1)); t += hop(.1, 1); X.append((t, 2, v, pr if not quiet else usual(), 0, 2))
            new = [q for q in range(40) if q not in s.srv[s.dep[v]]]; k = 3 if quiet else int(r.integers(6, 15)); X += [(t + r.random() * hop(.3, 1.5), 3, v, int(q), 0, 3) for q in r.choice(new, k, replace=False)]; t += hop(1, 4); last = v
            if kind != "insider": X.append((t, 4, v, w, 0, 4)); t += hop(.1, 1); X.append((t, 2, w, pr if not quiet else usual(), 0, 2)); last = w
            t += hop(.5, 4); q = int(r.choice(new)); X += [(t + i * 200, 5, last, q, float(np.exp(r.normal(2.4 if late else 3.2 if quiet else 4.8, .5))), 5) for i in range(3 if quiet else 8)]; t += hop(.5, 6); X += [(t + i * 600, 6, last, int(r.integers(25)) if late else 25 + a, float(np.exp(r.normal(2.2 if late else 3.4 if quiet else 5.2, .4))), 6) for i in range(2 if quiet else 4)]; E += [(*x, a) for x in X]; s.job[a] = dict(kind=kind, quiet=quiet, slow=late, people=(v, w) if kind != "insider" else (v,), t=(X[0][0], X[-1][0]), steps=len({x[5] for x in X}))
        E = [e if len(e) == 7 else (*e, 0) for e in E]; s.E = sorted(E); s.dep_of = lambda p: int(s.dep[p])          # (time, kind, person, where to / what, size, step, break-in: 0 = none)
def odd(F, learn=7):          # how unusual is each event, in bits? Compared only with what was there BEFORE: this person, his department, the whole firm
    mine, dep, all_ = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter); size = defaultdict(list); S = np.zeros(len(F.E), np.float32); fan = defaultdict(set)
    for i, (t, k, p, x, z, _, _) in enumerate(F.E):
        d = F.dep_of(p); a, b, c = mine[p, k], dep[d, k], all_[k]; n, m, g = sum(a.values()) if len(a) < 40 else 60, b.total() if hasattr(b, "total") else 1, c.total(); pa, pb, pc = a[x] / (n + 2), b[x] / (m + 20), c[x] / (g + 200); s = -np.log2(.55 * pa + .3 * pb + .14 * pc + .01 / 400)
        if k == 0: s = min(s, 6) * .5
        if k in (5, 6): L = size[p, k]; q = np.log(z + 1); mu, sd = (np.mean(L[-60:]), max(.5, np.std(L[-60:]))) if len(L) > 5 else (1.5, 1.); s = .5 * s + 2.2 * max(0, (q - mu) / sd - 1.5); L.append(q)
        if k == 4: s = s * .8 if p not in F.admin else 2.
        S[i] = s; a[x] += 1; b[x] += 1; c[x] += 1
    return S
def load(seed=0, **k):
    p = f"{os.environ.get('LAB_MODELS', '.')}/cache/soc-{seed}-{'-'.join(f'{a}{b}' for a, b in k.items())}.npy"; F = Firm(seed, **k)
    if not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); np.save(p, odd(F))
    F.odd = np.load(p); F.X = np.array([(e[0], e[1], e[2], e[3], e[6]) for e in F.E]); return F
