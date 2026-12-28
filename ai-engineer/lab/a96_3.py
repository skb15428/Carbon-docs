# Purpose: a small set on every change, a big one at night. What does each of them notice, how long does it take, and what if the night finds something and twelve changes have been merged by then?
import math, numpy as np
from evalset import ITEMS, VERSIONS, run
r = np.random.default_rng(0); SEC, PRICE, AT_ONCE = 4., .16, 20          # seconds per case (answer + marks), rupees per case, cases at the same time
def notices(n, loss, runs=20000, flip=.04): m = flip + loss; x = r.multinomial(n, [flip / 2 + loss, flip / 2, 1 - m], runs); d = (x[:, 0] - x[:, 1]) / n; s = np.sqrt((x[:, 0] + x[:, 1]) / n) / math.sqrt(n) + 1e-9; return np.mean(d > 1.64 * s)
print("cases | takes | costs | notices a loss of 30 points |  10  |  5  |  3"); [print(f"{n:5} | {n * SEC / AT_ONCE / 60:4.1f} min | ₹{n * PRICE:4.0f} | {notices(n, .3):26.0%} | {notices(n, .1):4.0%} | {notices(n, .05):3.0%} | {notices(n, .03):3.0%}") for n in (20, 40, 100, 300, 1000, 3000)]
if __name__ == "__main__":
    R = np.array([[x["ok"] for x in run(v)] for v in VERSIONS]); base = R[1]; learn, test = [0, 2, 3], [4, 5, 6]; names = list(VERSIONS)
    differ = (R[learn] != base).sum(0); pick = np.argsort(-differ, kind="stable")[:15]; other = lambda S: np.array([(R[v][S] != base[S]).sum() for v in test]); rnd = np.mean([other(r.choice(60, 15, replace=False)) for _ in range(5000)], 0)
    print(f"\n15 of the 60 real cases as a small set. Differences between v2 and the later versions that you'd see:\n{'':36}" + " | ".join(names[v][:24] for v in test)); print(f"{'all 60 cases':36}" + " | ".join(f"{x:{len(names[v][:24])}}" for x, v in zip(other(np.arange(60)), test))); print(f"{'15 at random (average)':36}" + " | ".join(f"{x:{len(names[v][:24])}.1f}" for x, v in zip(rnd, test))); print(f"{'15 that differed most before':36}" + " | ".join(f"{x:{len(names[v][:24])}}" for x, v in zip(other(pick), test)))
    print("\nthe nightly run is red, 12 changes since yesterday: try them all 12 runs; halve each time", math.ceil(math.log2(12)), "runs")
