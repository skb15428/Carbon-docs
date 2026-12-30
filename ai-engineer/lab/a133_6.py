# Purpose: the new search model goes live, but the index still holds the old model's vectors. What happens in between? And how do you change over without an evening of rubbish results?
import torch
from finder import ASK, NORMAL, TEXT, Enc, desk, keep, recall
if __name__ == "__main__":
    old, new = Enc(), keep("g24h", None); V0, V1 = old.vec(TEXT), new.vec(TEXT); T = NORMAL + [(q, {p}) for q, p in desk(1)]; print(f"121 questions, right passage first\nold questions, old index  {recall(old, T, 1, V0):.0%}\nnew questions, OLD index  {recall(new, T, 1, V0):.0%}   ← model switched, index forgotten\nold questions, new index  {recall(old, T, 1, V1):.0%}\nnew questions, new index  {recall(new, T, 1, V1):.0%}\n\nindex being filled piece by piece, new questions:")
    for s in (0, .25, .5, .75, 1): V = V0.clone(); n = int(s * len(V)); V[:n] = V1[:n]; print(f"   {s:4.0%} of the passages re-calculated: {recall(new, T, 1, V):.0%}")
    print(f"\nthe two models' vectors for the same passage: similarity {float((V0 * V1).sum(1).mean()):.2f} on average"); N = 2_000_000; print(f"re-calculating {N:,} passages: at 1,500 a second {N / 1500 / 60:.0f} minutes, ₹{N / 1500 / 3600 * 359:.0f} for the card; both indexes side by side for a week")
