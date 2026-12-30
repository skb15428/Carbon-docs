# team.py: three small agents (planner, worker, checker) who solve the shop sums from tasks.py together, all of them the same tiny model. Every answer is kept on disk. Used by page A15.
import re
from lab import chat
from tasks import number, tokens
def say(t, n, seed=0): a = chat([dict(role="user", content=t)], n, seed=seed); return a.split("</think>")[-1].strip()
def plan(x): return say(f"{x['q']}\n\nWrite only a numbered plan: which calculations are needed, in which order? At most 5 short steps, no results.", 130)
def work(x, p): return say(f"{x['q']}\n\nPlan:\n{p}\n\nFollow the plan. Calculate step by step in short lines. End with the final number.", 230)
def check(x, w): return say(f"{x['q']}\n\nA colleague's solution:\n{w}\n\nCheck every step against the question. If all is right write only: OK. If not write the right calculation in short lines and end with the final number.", 230)
def team(x, checker=True):          # → answer, tokens written, did the checker change anything?
    p = plan(x); w = work(x, p); a, n = number(w), tokens(p) + tokens(w)
    if not checker: return a, n, False
    c = check(x, w); n += tokens(c); ok = re.match(r"\W*ok\b", c.lower()) or number(c) is None; return (a if ok else number(c)), n, not ok and number(c) != a
if __name__ == "__main__":
    from tasks import make
    X = make(); R = [team(x) for x in X]; print(sum(a == x["want"] for x, (a, *_) in zip(X, R)), sum(n for _, n, _ in R) / 120)
