# Purpose: combining both: the vectors find the way in, the graph brings the neighbours. First on the shop's small handbook, then with 300 appliances and 300 parts more: from which size does the graph pay?
import re
import numpy as np
from a66_4 import HOPS
from a67_1 import G
from rag import P, answer, embed, right, scores, search
by_id = {p[0]: p for p in P}; names = sorted((n for n in G if len(n) > 1), key=len, reverse=True)
def entities(q): low = q.lower(); found = [n for n in names if re.search(rf"\b{re.escape(n.lower())}\b", low)]; codes = re.findall(r"\b[A-Z]{2}-\d+\b", q); found += [f"{c} {e}" for c in codes for e in re.findall(r"\bE\d\b", q) if f"{c} {e}" in G]; return list(dict.fromkeys(found))
def expand(q, steps=2):                                                       # walk along the edges, collect the sources of the edges, near ones first
    seen, edge, src = set(), entities(q), []
    for _ in range(steps):
        new = []
        for n in edge:
            for a, b, d in list(G.out_edges(n, data=True)) + (list(G.in_edges(n, data=True)) if G.degree(n) < 12 else []):
                if d["src"] in by_id and d["src"] not in src: src.append(d["src"])
                new += [x for x in (a, b) if x not in seen and x not in edge]
        seen |= set(edge); edge = list(dict.fromkeys(new))
    return src
def more(q, k): v = search(q, 4); near = [i for i, p in enumerate(P) if p[0] in expand(q) and p not in v]; s = scores(q); return v + [P[i] for i in sorted(near, key=lambda i: -s[i])[:k]]               # the graph proposes, the vectors sort
if __name__ == "__main__":
    print("8 two-step questions          both pages found | answered right")
    for name, f in (("vectors, 4 passages", lambda q: search(q, 4)), ("vectors, 6 passages", lambda q: search(q, 6)), ("graph only, 4 passages", lambda q: [by_id[s] for s in expand(q)[:4]]), ("vectors 4 + graph 2", lambda q: more(q, 2))): H = [f(q) for q, _, _ in HOPS]; print(f"{name:29} {sum(need <= {h[0] for h in hs} for (_, _, need), hs in zip(HOPS, H)):15} | {sum(bool(hs) and right(answer(q, hs), pat) for (q, pat, _), hs in zip(HOPS, H)):6}")
    rng = np.random.default_rng(0); part = rng.permutation(9000)[:300] + 1000; kind = ["filter", "hose", "valve", "sensor", "gasket", "switch"]; big = [f"Manual ZX-{i + 100}, error messages: E6 means that the {kind[i % 6]} is worn out. Replace it with part P-{part[i]}." for i in range(300)] + [f"Spare part P-{part[i]}: {kind[i % 6]}, price {rng.integers(50, 900)} rupees, in stock." for i in range(300)]
    W = embed(big); ask_ = [f"What does the part cost that error E6 on the ZX-{i + 100} asks for?" for i in range(0, 300, 6)]; E = embed(ask_, kind="query"); need = [{i, i + 300} for i in range(0, 300, 6)]; where = {f"P-{p}": i + 300 for i, p in enumerate(part)}
    print("\n600 passages more, 50 two-step questions: both pages found")
    for k in (4, 6, 20, 100): print(f"  vectors, {k:3} passages:            {np.mean([n <= set(np.argsort(-(W @ e))[:k].tolist()) for n, e in zip(need, E)]):4.0%}")
    name = {c: i for i, t in enumerate(big[:300]) for c in re.findall(r"ZX-\d+", t)}; step = lambda v: set(v) | {where[c] for i in v for c in re.findall(r"P-\d{4}", big[i]) if c in where}                                       # follow the edges "asks for part"
    for title, start in (("way in by vectors (2 hits)", lambda q, e: [int(i) for i in np.argsort(-(W @ e))[:2]]), ("way in by the exact name", lambda q, e: [name[c] for c in re.findall(r"ZX-\d+", q) if c in name])): H = [step(start(q, e)) for q, e in zip(ask_, E)]; print(f"  graph, one step, {title:27}: {np.mean([n <= h for n, h in zip(need, H)]):4.0%}, about {np.mean([len(h) for h in H]):.0f} passages")
