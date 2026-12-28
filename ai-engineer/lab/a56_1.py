# Purpose: three ways of measuring "close": cosine, dot product, distance. Shows with real text vectors that all three give the same order at length 1, and what happens if long vectors get into it.
import numpy as np
from lab import embed
DOCS = ["Goods may be sent back within 30 days.", "Refunds arrive on your card within five days.", "The courier rings twice and leaves a note.", "Track an order with its number.", "Damaged displays are replaced under warranty.", "Our shop in Pune opens at nine."]
D, q = embed(DOCS), embed(["When do I get my money back?"], kind="query")[0]
cos, dot, dist = D @ q / np.linalg.norm(D, axis=1) / np.linalg.norm(q), D @ q, np.linalg.norm(D - q, axis=1)
print("length 1:   order by cosine", (-cos).argsort().tolist(), "| dot product", (-dot).argsort().tolist(), "| distance", dist.argsort().tolist()); print("distance² = 2 − 2 · cosine:", np.allclose(dist ** 2, 2 - 2 * cos, atol=1e-5))
L = D * np.array([1, 1, 1, 1, 1, 2.2])[:, None]                               # one vector is longer than the others, e.g. because it was never scaled
print("one long one: cosine:", DOCS[(L @ q / np.linalg.norm(L, axis=1)).argmax()], "\n              dot product:", DOCS[(L @ q).argmax()], "\n              distance:", DOCS[np.linalg.norm(L - q, axis=1).argmin()])
