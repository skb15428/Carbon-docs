# Purpose: two companies begin with the same model. One throws the feedback away, the other turns it into labels, evals and repairs every week. After a year; and what happens when both get a much better base model?
import numpy as np
def year(weeks=52, repair=0., slow=.035, jump=26, seed=0):          # mistakes in %: known kinds (get repaired) and new ones (keep on coming in)
    r = np.random.default_rng(seed); own, out, cases = 18., [], 150
    for w in range(weeks): own += r.normal(.12, .05); own -= repair * own; own = own * .75 if w == jump else own; cases += 40 if repair else 0; out.append(100 - own)
    return out, cases
if __name__ == "__main__":
    A, ca = year(); B, cb = year(repair=.03); print("answers right after … weeks | 0    | 13   | 25   | 27 (new base model for both) | 52"); [print(f"{n:27} | " + " | ".join(f"{x[i]:.0f}%" for i in (0, 13, 25)) + f"  | {x[27]:.0f}%{'':25} | {x[51]:.0f}%   ({c:,} eval cases)") for n, x, c in (("no wheel", A, ca), ("with a wheel", B, cb))]; print("\nthe new model helps both; the lead stays. And whoever has 2,000 real cases knows after an evening whether the new model's better for HIM\nwhat can be copied: the prompt, the model, the idea. What can't: labelled mistakes from your own customers")
