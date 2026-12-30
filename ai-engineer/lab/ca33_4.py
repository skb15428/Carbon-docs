# Purpose: the break-in moves: Asha's computer, then Ravi's, then a server. Each case by itself looks harmless. A graph connects them. But everybody talks to the mail server: whoever connects everything gets one single ball of wool.
import numpy as np
from ca33_3 import *
def link(I, how, hours=30):          # nodes: persons, servers, programs, places. Two unusual events belong together if they share a node within 30 hours
    par = {}
    def root(x):
        while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
        return x
    use = Counter(); node = lambda i: [("person", p[i])] + {1: [("place", F.E[i][3])], 2: [("program", F.E[i][3])], 3: [("server", F.E[i][3])], 4: [("person", F.E[i][3])], 5: [("server", F.E[i][3])], 6: [("target", F.E[i][3])], 0: []}[k[i]]; who = defaultdict(set)
    for i in I: [who[x].add(p[i]) for x in node(i)]
    last = {}
    for i in sorted(I, key=lambda i: t[i]):
        for x in node(i):
            if how == "persons only" and x[0] != "person": continue
            if how == "without busy nodes" and x[0] != "person" and len(who[x]) > 4: continue          # what more than four people touch connects nobody
            if x in last and t[i] - t[last[x]] < hours * H: par[root(i)] = root(last[x])
            last[x] = i
    G = defaultdict(list); [G[root(i)].append(i) for i in I]; return list(G.values())
def worth(I):          # how many different kinds, in a sensible order, by how many people
    s = points(I); ks = [k[i] for i in sorted(I, key=lambda i: t[i])]; first = {}; [first.setdefault(x, n) for n, x in enumerate(ks)]; good = sum(first[x] < first[y] for x, y in ((1, 3), (2, 3), (3, 5), (4, 5), (5, 6), (1, 6), (0, 1)) if x in first and y in first); return s + 3 * good - 1.5 * max(0, len({p[i] for i in I}) - 3)
if __name__ == "__main__":
    I = [i for i in W if F.odd[i] > 7]; print(f"{len(I):,} unusual events in a week\n\nconnected by                   | stories | largest one | break-ins in one piece | first 10 a day: break-ins in them | of 100 real")
    base = sorted(episodes(7).values(), key=lambda X: -points(X)); real = lambda X: {a[i] for i in X if a[i]}
    def row(n, G, f): G = sorted(G, key=lambda X: -f(X)); whole = 0
    for n, G, f in (("not at all: person, six hours", base, points), ("the same person", link(I, "persons only"), worth), ("everything they share", link(I, "everything"), worth), ("without busy nodes", link(I, "without busy nodes"), worth)):
        G = sorted(G, key=lambda X: -f(X)); piece = 0
        for j in range(1, J + 1): mine = [i for i in I if a[i] == j]; best = max((sum(a[i] == j for i in X), -len(X)) for X in G); piece += len(mine) > 0 and best[0] >= .9 * len(mine) and -best[1] < 3 * len(mine) + 10
        T = G[:70]; print(f"{n:31}| {len(G):7,} | {max(map(len, G)):11,} | {piece:14} of {J}     | {len(set().union(*map(real, T))):21} of {J}       | {100 * np.mean([bool(real(X)) for X in T]):.0f}")
    G = sorted(link(I, "without busy nodes"), key=lambda X: -worth(X)); X = next(x for x in G if real(x)); j = min(real(X)); print(f"\nthe story at the top that's real (break-in {j}, {F.job[j]['kind']}):"); seen = set()
    for i in sorted(X, key=lambda i: t[i]):
        key = (k[i], p[i]); 
        if key in seen: continue
        seen.add(key); print(f"   {t[i] / H - t[min(X, key=lambda i: t[i])] / H:5.1f} h  person {p[i]:4}  {KIND[k[i]]:10} {F.odd[i]:4.1f} bits")
