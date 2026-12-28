# Purpose: "What is this handbook about?" No passage says that. Links passages that are similar to a network, finds groups in it (communities), has each one summarised, and compares: how much of the handbook does an ordinary search see for this question?
import re, networkx as nx, numpy as np
from collections import Counter
from lab import ask, embed
from rag import DOCS, P, PUBLIC, TEXTS, V
ids = np.flatnonzero(PUBLIC); X = V[ids]; X = X - X.mean(0); X /= np.linalg.norm(X, axis=1, keepdims=True); S = X @ X.T; np.fill_diagonal(S, -1); G = nx.Graph(); G.add_nodes_from(range(len(ids)))
for i in range(len(ids)):
    for j in np.argsort(-S[i])[:4]: G.add_edge(i, int(j), weight=float(max(S[i, j], .01)))                                                                      # each passage with its 4 most similar ones
groups = sorted(nx.community.louvain_communities(G, seed=1, resolution=.8), key=len, reverse=True)
def summary(g): return ask("These are headings of a shop's handbook:\n" + "\n".join(f"- {DOCS[P[ids[i]][1]][0]}: {P[ids[i]][2]}" for i in list(g)[:14]) + "\n\nWhat is the common subject? Answer with 3 to 6 words.", max_tokens=20).split("\n")[0]
print(f"{len(ids)} passages, {G.number_of_edges()} links, {len(groups)} groups")
for g in groups: d = Counter(P[ids[i]][1] for i in g); print(f"  {len(g):2} passages: {summary(g)[:52]:52} ({', '.join(x for x, _ in d.most_common(3))})")
q = "What are the main topics of this handbook?"; o = [int(i) for i in np.argsort(-np.where(PUBLIC, V @ embed([q], kind='query')[0], -9))]; where = {int(ids[i]): k for k, g in enumerate(groups) for i in g}
for k in (4, 10, 20): print(f"ordinary search with {k:2} passages: touches {len({where[i] for i in o[:k]})} of {len(groups)} groups")
print("first hits:", [P[i][0] for i in o[:4]])
