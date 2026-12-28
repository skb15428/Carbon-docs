# Purpose: how much thinking to buy? The same 24 requests without a thought, always with one, and with a switch in front: a simple rule decides which requests are worth a thought. Counts what gets done and how much is written.
import re
from desk import TASKS, agent
plain, think = [agent(t) for t, *_ in TASKS], [agent(t, think=True) for t, *_ in TASKS]
def hard(t): return not re.search(r"\b1\d{3}\b|[A-Z]{2}-\d+", t) or " and " in t or t.count(".") > 1 and "Today" not in t        # no number or code to start with, or two wishes
def show(name, R): ok = [bool(c(db, a)) for (a, _, db), (_, _, c) in zip(R, TASKS)]; w = sum(len(str(x)) for a, tr, _ in R for x in tr) // 4; print(f"{name:34} {sum(ok):2} of 24 | easy {sum(o for o, (t, *_) in zip(ok, TASKS) if not hard(t)):2} of {sum(not hard(t) for t, *_ in TASKS)} | hard {sum(o for o, (t, *_) in zip(ok, TASKS) if hard(t)):2} of {sum(hard(t) for t, *_ in TASKS)} | tool calls {sum(len(tr) for _, tr, _ in R)}")
show("no thought", plain); show("a thought before every step", think); show("a switch: think only if it's hard", [th if hard(t) else pl for pl, th, (t, *_) in zip(plain, think, TASKS)])
print("\n“hard” according to the rule, e.g.:\n  " + "\n  ".join([t for t, *_ in TASKS if hard(t)][:4]))
