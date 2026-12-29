# Purpose: 40 wrong answers, and nobody knows why. With a trace you can say for each of them which step was the FIRST to go wrong. Then the list says where the work is worthwhile.
import numpy as np
from collections import Counter
STEPS = ["understand the question", "search", "sort anew", "put the prompt together", "model writes", "check at the exit"]
def verdict(t):          # t: what the trace says; the first step whose output is already wrong
    if not t["search question fits"]: return STEPS[0]
    if t["right passage"] not in t["found 12"]: return STEPS[1]
    if t["right passage"] not in t["kept 3"]: return STEPS[2]
    if not t["passage in prompt"]: return STEPS[3]
    if not t["answer right"]: return STEPS[4] if t["check says"] == "stop" or not t["check could see it"] else STEPS[5]
def example(r):          # made up, but with the usual shares
    k = r.choice(6, p=[.12, .38, .10, .15, .18, .07]); t = {"right passage": 7, "search question fits": k != 0, "found 12": [7] * (k > 1) + [1, 2], "kept 3": [7] * (k > 2) + [1], "passage in prompt": k > 3, "answer right": False, "check could see it": k == 5, "check says": "pass"}; return t
if __name__ == "__main__":
    r = np.random.default_rng(3); C = Counter(verdict(example(r)) for _ in range(40)); print("40 wrong answers, the first step that went wrong:"); [print(f"   {s:26} {C[s]:3}  {'█' * C[s]}") for s in STEPS]; m = C.most_common(1)[0]; print(f"\nwithout a trace all 40 look like “the model is stupid”; really it was the model in {C[STEPS[4]]} cases\n→ first job: {m[0]} ({m[1]} of 40)")
