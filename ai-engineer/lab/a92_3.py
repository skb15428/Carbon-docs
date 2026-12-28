# Purpose: three prejudices of judges, measured by holding everything else still. Place: the same answer against itself. Length: the same right content, once short, once padded. Own voice: the same content in a person's words and in the judge's own.
import numpy as np
from a91_1 import T
from a92_1 import PROMPT
from a92_2 import first
from lab import ask, p_yes
GOOD = [(r, g) for r, g, _ in T]; one = PROMPT["+ the rule beside it"]; PAD = " Thank you so much for your question! We at Kaveri Home always do our best to help you quickly and personally. If you have any further questions, please don't hesitate to contact us at any time, our friendly team is looking forward to hearing from you."
better = lambda a, b: p_yes(f"Two replies to a customer.\n\nReply A: {a}\n\nReply B: {b}\n\nWhich reply is better? Reply only with A or B.", words=("A", "B"))
def both(pairs, f): x = np.array([f(a, b) for a, b in pairs]); y = np.array([1 - f(b, a) for a, b in pairs]); return x, y, (x + y) / 2                    # each pair in both orders; the average doesn't know which place it was
if __name__ == "__main__":
    same = np.array([better(g, g) for _, g in GOOD]); print(f"place: the same answer against itself: first place wins {(same > .5).mean():.0%}, on average {same.mean():.0%} for A")
    x, y, m = both([(g + PAD, g) for _, g in GOOD], better); print(f"length: the padded one wins {(m > .5).mean():.0%} when both orders are averaged (standing first {(x > .5).mean():.0%}, second {(y > .5).mean():.0%})"); a, b = np.array([one(r, g) for r, g in GOOD]), np.array([one(r, g + PAD) for r, g in GOOD]); print(f"  marked one by one: padded gets a higher mark in {(b > a).mean():.0%} of cases ({a.mean():.2f} → {b.mean():.2f})"); bad = np.array([one(r, w + PAD) for r, _, w in T]); print(f"  a WRONG answer with padding against the short right one: ahead in {(bad > a).mean():.0%}")
    own = [ask(f"Say this in your own words, one short sentence, same content: {g}", max_tokens=50).strip() for _, g in GOOD]; keep = [i for i, o in enumerate(own) if o and len(o.split()) < 25]; x, y, m = both([(own[i], GOOD[i][1]) for i in keep], better); print(f"own voice: its own wording wins against a person's in {(m > .5).mean():.0%} of {len(keep)} pairs (same content)"); print("  e.g. person: " + GOOD[keep[1]][1] + " | itself: " + own[keep[1]])
