# Purpose: solution to the exercise: a doorman for uploads. Fingerprint of 64 bits, found quickly among millions by looking up pieces of it, groups with ONE representative instead of endless chains, and mirrored ones are noticed too.
import numpy as np
from collections import defaultdict
def fingerprint(g): g = np.asarray(g, float); h, w = g.shape; P = np.array([[g[i * h // 8:(i + 1) * h // 8, j * w // 9:(j + 1) * w // 9].mean() for j in range(9)] for i in range(8)]); return int("".join("01"[int(v)] for v in (P[:, 1:] > P[:, :-1] + .5).ravel()), 2)          # +0.5: an even surface mustn't flicker
class Doorman:
    def __init__(s, most=7, bands=8): s.most, s.b, s.T, s.rep, s.group, s.tested = most, bands, [defaultdict(list) for _ in range(bands)], [], defaultdict(list), 0
    def _parts(s, f): k = 64 // s.b; return [(f >> (i * k)) & ((1 << k) - 1) for i in range(s.b)]
    def near(s, f):          # 7 different bits can't spoil all 8 pieces: so at least one piece is exactly the same
        c = {r for t, p in zip(s.T, s._parts(f)) for r in t[p]}; s.tested += len(c); best = min(((s.rep[r] ^ f).bit_count(), r) for r in c) if c else (99, None); return best[1] if best[0] <= s.most else None
    def add(s, name, g):          # → (number of the group, “new” | “known” | “mirrored”)
        g = np.asarray(g); f = fingerprint(g)
        for x, how in ((f, "known"), (fingerprint(g[:, ::-1]), "mirrored")):
            if (r := s.near(x)) is not None: s.group[r].append(name); return r, how
        r = len(s.rep); s.rep.append(f); [t[p].append(r) for t, p in zip(s.T, s._parts(f))]; s.group[r].append(name); return r, "new"          # only the representative is compared later: no chains
if __name__ == "__main__":
    r = np.random.default_rng(0); pic = lambda: np.kron(r.integers(0, 255, (12, 12)), np.ones((8, 8))) * .7 + np.linspace(0, 70, 96)[None] * r.choice([-1, 1]) + 40; O = [pic() for _ in range(3000)]; d = Doorman(); assert all(d.add(i, x)[1] == "new" for i, x in enumerate(O)); n0 = len(d.rep); d.tested = 0; ok = mir = 0
    for i in range(500): x = O[i] * .8 + 12 + r.normal(0, 4, (96, 96)); ok += d.add(f"copy {i}", x)[1] == "known"; g, how = d.add(f"mirror {i}", O[i][:, ::-1]); mir += how == "mirrored" or how == "known"
    print(f"3,000 pictures: {n0} groups; 500 darker copies recognised: {ok}, mirrored ones: {mir}; compared per question: {d.tested / 1000:.0f} of {n0}"); assert ok > 490 and mir > 490 and d.tested / 1000 < .1 * n0
    e = Doorman(most=7); base = 0; e.rep.append(base); [t[p].append(0) for t, p in zip(e.T, e._parts(base))]; assert e.near((1 << 7) - 1) == 0 and e.near((1 << 8) - 1) is None; step = [(1 << (5 * k)) - 1 for k in range(1, 9)]; assert [e.near(x) is not None for x in step] == [True] + [False] * 7; print("a chain of small steps doesn't end up in one group; everything right")
