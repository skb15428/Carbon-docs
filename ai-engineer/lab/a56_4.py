# Purpose: the curse of dimensionality. In many directions everything is about equally far away. Compares random points with real text vectors: how much closer is the nearest than an average one?
import numpy as np
from pydoc_data.topics import topics
from lab import embed
rng = np.random.default_rng(0); print("random points\n  dimensions | nearest | average | farthest | nearest : average")
for d in (2, 8, 32, 128, 1024):
    X = rng.normal(size=(5000, d)); q = rng.normal(size=(50, d)); s = np.sort(np.linalg.norm(X[None] - q[:, None], axis=2) if d < 200 else np.sqrt(np.maximum(0, (X ** 2).sum(1) + (q ** 2).sum(1)[:, None] - 2 * q @ X.T)), axis=1); a, b, c = s[:, 0].mean(), s.mean(), s[:, -1].mean(); print(f"  {d:10} | {a:7.2f} | {b:7.2f} | {c:8.2f} | {a / b:.0%}")
T = [" ".join(t.split()[i:i + 120]) for t in topics.values() for i in range(0, min(len(t.split()), 1500), 120) if len(t.split()[i:i + 120]) > 30]
for m, name in (("bge", "bge-small"), ("minilm", "MiniLM")): V = embed(T, m); d = np.sqrt(np.maximum(0, 2 - 2 * V @ V.T)); np.fill_diagonal(d, 9); near = np.sort(d, 1)[:, 0].mean(); np.fill_diagonal(d, np.nan); print(f"real texts, {name} (384 numbers): nearest {near:.2f}, average {np.nanmean(d):.2f} -> {near / np.nanmean(d):.0%}; directions really used: {1 / np.sum((np.linalg.svd(V - V.mean(0), compute_uv=False) ** 2 / np.sum(np.linalg.svd(V - V.mean(0), compute_uv=False) ** 2)) ** 2):.0f}")
