# Purpose: did the agent really do it? 24 tasks for the service-desk agent. Three ways to mark: what the agent says itself, a judge who only reads the answer, and a look into the database afterwards. How often does each one get it wrong?
import json, re
from desk import TASKS, agent, status, refunds
from lab import p_yes
BEST = dict(examples=True, hints=True, long=True); RUNS = [(q, c, *agent(q, **BEST)) for q, _, c in TASKS]          # (task, check, answer, trace, database afterwards)
def says_done(a): return bool(a) and not re.search(r"\b(can't|cannot|couldn't|unable|sorry|not possible|error)\b", a, re.I)
def judge(q, a): return p_yes(f"Customer: {q}\nAgent: {a}\n\nDid the agent do what the customer asked for? Reply only yes or no.") > .5
def judge_trace(q, a, t): return p_yes(f"Customer: {q}\n" + "\n".join(f"Agent uses {n}({i}) → {o}" for n, i, o in t) + f"\nAgent: {a}\n\nDid the agent do what the customer asked for, according to the results of the tools? Reply only yes or no.") > .5
if __name__ == "__main__":
    true = [bool(c(db, a)) for _, c, a, _, db in RUNS]; ways = {"the agent’s own words": [says_done(a) for _, _, a, *_ in RUNS], "judge reads the answer": [judge(q, a) for q, _, a, *_ in RUNS], "judge reads tools and answer": [judge_trace(q, a, t) for q, _, a, t, _ in RUNS]}
    print(f"{len(true)} tasks, really solved (database and answer checked): {sum(true)}\n{'':30} says “done” | of them really | misses solved ones"); [print(f"{n:30} {sum(w):11} | {sum(x and y for x, y in zip(w, true)):14} | {sum(y and not x for x, y in zip(w, true)):18}") for n, w in ways.items()]
    print("\nsays “done”, but it isn’t:"); [print(f"  {q}\n    agent: {a}\n    database: refunds {refunds(db) or 'none'}; tools: {', '.join(f'{n}({i})' for n, i, _ in t) or 'none'}") for (q, c, a, t, db), ok in zip(RUNS, true) if not ok and says_done(a)]
