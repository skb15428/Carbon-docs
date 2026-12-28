# Purpose: judge one answer by itself, or put two side by side? The same 24 pairs, the same tiny model. And two prejudices at once: does the first place win? Every pair is asked in both orders.
import numpy as np
from a91_1 import T
from a92_1 import PROMPT, auc
from lab import p_yes
def first(r, a, b): return p_yes(f"Rule of the shop: {r}\n\nAnswer A: {a}\nAnswer B: {b}\n\nWhich answer agrees with the rule? Reply only with A or B.", words=("A", "B"))        # probability of "A"
if __name__ == "__main__":
    one = PROMPT["+ the rule beside it"]; G, B = np.array([one(r, g) for r, g, _ in T]), np.array([one(r, b) for r, _, b in T]); f1, f2 = np.array([first(r, g, b) for r, g, b in T]), np.array([first(r, b, g) for r, g, b in T]); n = len(T)
    print(f"24 pairs, the right one is chosen\n  marked one by one, the higher mark wins:        {(G > B).sum()} of {n}\n  side by side, right one stands first:           {(f1 > .5).sum()} of {n}\n  side by side, right one stands second:          {(f2 < .5).sum()} of {n}\n  asked in both orders, average:                  {(f1 + 1 - f2 > 1).sum()} of {n}\n  only where both orders agree:                   {((f1 > .5) & (f2 < .5)).sum()} right, {((f1 < .5) & (f2 > .5)).sum()} wrong, {((f1 > .5) == (f2 > .5)).sum()} “undecided”")
    print(f"\nchooses the first place in {((f1 > .5).sum() + (f2 > .5).sum()) / (2 * n):.0%} of all questions; without a prejudice it would be 50%")
