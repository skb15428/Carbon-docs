# Purpose: MRR and nDCG by hand. Five lists of results that all have the same recall@5, and what the numbers for the order make of them. Then: does the place count for the answer? The right passage is put in place 1, 3 or 6 among wrong ones, and the tiny model answers.
import math, numpy as np
from a93_1 import recall, precision, rr, ndcg
GAIN = {"A": 3, "B": 1}          # A answers the question (3 points), B helps a little (1 point), – is something else
LISTS = {"A B – – –": "ABxyz", "B A – – –": "BAxyz", "– – – A B": "xyzAB", "– – – B A": "xyzBA", "A – – – B": "AxyzB"}
print("order       recall@5 | precision@5 | 1/place of the first hit | nDCG@5 | nDCG if both counted the same")
for name, l in LISTS.items(): l = list(l); print(f"{name:11} {recall(l, {'A', 'B'}, 5):8.0%} | {precision(l, {'A', 'B'}, 5):11.0%} | {rr(l, {'A', 'B'}):24.2f} | {ndcg(l, GAIN, 5):6.2f} | {ndcg(l, {'A': 1, 'B': 1}, 5):.2f}")
print("\nnDCG of “B A – – –” in five lines")
got = [1, 3, 0, 0, 0]; best = [3, 1, 0, 0, 0]; w = [1 / math.log2(i + 2) for i in range(5)]
print("  weight of the places:  " + "  ".join(f"{x:.2f}" for x in w)); print("  gain × weight:         " + "  ".join(f"{g * x:.2f}" for g, x in zip(got, w)) + f"   sum {sum(g * x for g, x in zip(got, w)):.2f}")
print("  best order:            " + "  ".join(f"{g * x:.2f}" for g, x in zip(best, w)) + f"   sum {sum(g * x for g, x in zip(best, w)):.2f}"); print(f"  nDCG = {sum(g * x for g, x in zip(got, w)):.2f} / {sum(g * x for g, x in zip(best, w)):.2f} = {sum(g * x for g, x in zip(got, w)) / sum(g * x for g, x in zip(best, w)):.2f}")
Q = {"warranty": 1, "returns": 2, "Ladakh": 1, "pacemaker": None, "invoice": 5}; print("\nMRR of five questions (place of the first hit): " + ", ".join(f"{q} {p or 'none'}" for q, p in Q.items())); print("  (1 + 1/2 + 1 + 0 + 1/5) / 5 =", round(sum(1 / p if p else 0 for p in Q.values()) / 5, 2))
from evalset import answer, right, refused
from rag import KNOWN, P, scores
ID = {p[0]: p for p in P}
def hits(q, want, place, k): others = [P[i] for i in np.argsort(-scores(q)) if P[i][0] not in want][:k - 1]; return others[:place - 1] + [ID[want[0]]] + others[place - 1:]
def good(place, k): return sum(bool(right(a := answer(q, hits(q, list(w), place, k)), pat) and not refused(a)) for q, pat, w, _ in KNOWN)
print("\nanswers right with the right passage in place … of 6: " + ", ".join(f"{p}: {good(p, 6)} of {len(KNOWN)}" for p in (1, 3, 6)) + f"; alone, nothing else beside it: {good(1, 1)}")
