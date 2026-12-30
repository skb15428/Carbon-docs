# Purpose: when is it worth the trouble? The same 400 new messages used in four ways: as ordinary examples, as pairs, as points; and what had to be known for that. Tickets right, and minutes of calculating.
import copy, json, time
from prefer import POOL, TEST, dpo, grpo, keep, pairs, right, score, start
from tune import fit
P, GOLD = POOL[:400], dict(POOL)
def clock(name, f):
    import os; from lab import DIR; p = f"{DIR}/cache/time-{name}.json"; t = time.time(); m = keep(name, f)
    if not os.path.exists(p): json.dump(time.time() - t, open(p, "w"))
    return m, json.load(open(p)) / 60
if __name__ == "__main__":
    print("start: an ordinary fine-tune, then 400 new messages\nhow                               | needed for each message         | tickets right | minutes"); print(f"{'nothing more':33} | {'':31} | {score(start(), TEST)['all']:13.0%} |")
    for n, need, name, f in (("ordinary examples (SFT)", "the right ticket", "six-sft", lambda: fit(copy.deepcopy(start()), P, 150, 3e-4, how="full")), ("pairs (DPO)", "which one's better?", "six-dpo", lambda: dpo(copy.deepcopy(start()), pairs(start(), P, 4), 150, 3e-5, 1., hold=1.)), ("points (GRPO)", "how many fields are right?", "six-grpo", lambda: grpo(copy.deepcopy(start()), P, lambda q, t: right(t, GOLD[q]), 100, 2e-5))): m, t = clock(name, f); print(f"{n:33} | {need:31} | {score(m, TEST)['all']:13.0%} | {t:.1f}", flush=True)
