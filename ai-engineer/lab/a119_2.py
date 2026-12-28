# Purpose: caching by meaning: two questions with other words but the same sense should find the same answer. 30 stored questions, 60 that mean the same, 60 that only sound like it. From which similarity on do you say “known”? Two embedding models, really measured.
import numpy as np
from lab import embed
from twins import ASKED, OTHER, SAME
def sims(model): A, S, O = [embed([q for q in x], model, "query") for x in (ASKED, [q for _, q in SAME], [q for _, q in OTHER])]; return S @ A.T, O @ A.T
def rate(s, o, th): hit = s.max(1) >= th; ok = hit & (s.argmax(1) == np.array([i for i, _ in SAME])); wrong = o.max(1) >= th; return ok.mean(), wrong.mean(), (hit & ~ok).mean()
if __name__ == "__main__":
    for m in ("bge", "minilm"):
        s, o = sims(m); print(f"\n{m}: similarity of the pairs: same meaning {np.median(s.max(1)):.2f} in the middle, only sounds alike {np.median(o.max(1)):.2f}\nknown from | same meaning found | sounds alike: wrong answer given")
        for th in (.75, .8, .85, .9, .95): a, b, c = rate(s, o, th); print(f"{th:10} | {a:18.0%} | {b:.0%}")
