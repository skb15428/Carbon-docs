# Purpose: solved once or solved every time? 24 tasks, five runs each with temperature 0.7. pass@k: at least one of k runs succeeds (good for programming, where tests pick the right one). pass^k: all k succeed (that's what a customer needs).
import json
from math import comb
from desk import TASKS, agent, schema
from lab import chat
def brain(seed):
    def step(m, tools, think):
        t = chat(m, max_tokens=120, temperature=.7, seed=seed, response_format=schema(tools))
        try: return json.loads(t)
        except ValueError: return {"tool": "answer", "input": t[:80]}
    return step
def any_of(c, n, k): return 1 - comb(n - c, k) / comb(n, k)          # draw k of the n runs: at least one is good
def all_of(c, n, k): return comb(c, k) / comb(n, k)                   # … all are good
if __name__ == "__main__":
    N = 5; W = [sum(bool(c(db, a)) for s in range(N) for a, t, db in [agent(q, examples=True, hints=True, long=True, brain=brain(s))]) for q, _, c in TASKS]
    print("solved in … of 5 runs:", ", ".join(f"{k}: {W.count(k)} tasks" for k in range(N + 1))); print(f"\n  k | pass@k (at least one) | pass^k (every one)"); [print(f"  {k} | {sum(any_of(c, N, k) for c in W) / 24:21.0%} | {sum(all_of(c, N, k) for c in W) / 24:.0%}") for k in range(1, N + 1)]
    print("\nif every task had the same probability p, pass^k would be p^k:"); [print(f"  p = {p:.0%}: " + ", ".join(f"{k} times in a row {p ** k:.0%}" for k in (1, 3, 8, 20))) for p in (.7, .9, .99)]
    print("\ntasks that are sometimes solved, sometimes not:"); [print(f"  {w} of 5: {q}") for w, q in [(w, q[0]) for w, q in zip(W, TASKS) if 0 < w < N][:6]]
