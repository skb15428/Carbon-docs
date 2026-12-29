# Purpose: before the first training run: are we ready? A check with numbers instead of a feeling: how far do two people agree on the labels, are there enough of every kind, and is the exam large enough to see an improvement at all?
import math, numpy as np
from collections import Counter
def agree(a, b): p = np.mean([x == y for x, y in zip(a, b)]); ca, cb = Counter(a), Counter(b); e = sum(ca[k] * cb[k] for k in ca) / len(a) ** 2; return p, (p - e) / (1 - e)          # agreement, and with chance taken out (kappa)
def exam(diff, differ=.2): return math.ceil((1.96 + .84) ** 2 * (differ - diff ** 2) / diff ** 2)          # how many test cases to see a difference with 80% certainty; differ: share on which the two versions don't both do the same
def ready(d):
    p, k = agree(*d["two people"]); few = {c: n for c, n in Counter(d["labels"]).items() if n < 50}; need = exam(d["hoped for"] - d["prompt alone"]); out = []
    if d["prompt alone"] is None or d["tries at the prompt"] < 5: out.append("the prompt hasn't been tried out properly")
    if k < .8: out.append(f"two people agree only {p:.0%} (kappa {k:.2f}): write down the rules first")
    if few: out.append(f"too few examples of {few}")
    if d["test cases"] < need: out.append(f"the exam has {d['test cases']} cases, {need} are needed to see +{d['hoped for'] - d['prompt alone']:.0%}")
    if not d["who looks after it"]: out.append("nobody is responsible for it after the launch")
    return out
def people(n, slip, r, K=("broken", "late", "wrong", "missing"), P=(.5, .3, .18, .02)): a = r.choice(K, n, p=P); b = np.where(r.random(n) < slip, r.choice(K, n, p=P), a); return a.tolist(), b.tolist()
if __name__ == "__main__":
    r = np.random.default_rng(0); first = dict(zip(("two people", "labels"), (people(200, .4, r), people(800, 0, r)[0]))) | {"prompt alone": .85, "hoped for": .90, "tries at the prompt": 2, "test cases": 60, "who looks after it": ""}
    print("first look:"); [print("  ✗", x) for x in ready(first)]
    later = dict(zip(("two people", "labels"), (people(200, .1, r), people(800, 0, r)[0] + ["missing"] * 60))) | {"prompt alone": .85, "hoped for": .90, "tries at the prompt": 12, "test cases": 700, "who looks after it": "Ravi"}
    print("six weeks later:", ready(later) or "✓ ready"); print("\nimprovement hoped for | test cases needed"); [print(f"{d:21.0%} | {exam(d):,}") for d in (.02, .05, .10, .20)]
