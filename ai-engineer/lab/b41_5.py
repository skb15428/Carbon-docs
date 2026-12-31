# Purpose: step 5: why eight stories. 24 common behavioural questions for senior roles, each needing a theme; the eight stories each cover several themes. Which questions each story can answer, the fewest stories that answer every question once, and why you want two options for each (a loop can ask the same kind of question twice).
from itertools import combinations
from stories import STORIES
Q = {"a time you took ownership beyond your role": "ownership", "a project you're proudest of": "customer", "a disagreement with your manager": "conflict", "a conflict inside your team": "conflict",
     "pushing back on a deadline or a request": "pushback", "a time you failed": "failure", "your biggest mistake": "mistake", "a time you were wrong": "wrong", "changing your mind": "wrong",
     "influencing people without authority": "influence", "convincing a sceptical stakeholder": "influence", "an ambiguous project": "ambiguity", "prioritising with too little time": "priority",
     "a tight deadline": "deadline", "a decision with incomplete data": "decision with data", "using data to settle an argument": "decision with data", "mentoring someone": "mentoring",
     "feedback you received": "feedback", "feedback you gave": "mentoring", "learning something fast": "learning fast", "a time you put the customer first": "customer",
     "raising a safety or ethics concern": "safety", "making an AI system safer": "safety", "a risk you took": "ownership"}
can = {q: [k for k, s in STORIES.items() if t in s["themes"]] for q, t in Q.items()}
if __name__ == "__main__":
    print(f"{len(Q)} questions, {len(STORIES)} stories")
    for k, s in STORIES.items(): print(f"  {k:18} answers {sum(k in v for v in can.values()):2} questions   ({s['from']})")
    one = [q for q, v in can.items() if len(v) == 1]; none = [q for q, v in can.items() if not v]
    print(f"questions with no story: {len(none)}; with only one: {len(one)}: {', '.join(one) if one else '-'}")
    for n in range(1, len(STORIES) + 1):
        best = [c for c in combinations(STORIES, n) if all(set(v) & set(c) for v in can.values())]
        if best: print(f"fewest stories that answer every question once: {n}, for example {', '.join(best[0])}"); break
    two = sum(len(v) >= 2 for v in can.values()); print(f"with all eight, {two} of {len(Q)} questions have two or more stories to choose from")
    thin = sorted({Q[q] for q in one}); print(f"thin themes: {', '.join(thin)}; a second story for each, or an honest second theme on one you have, closes the gap (the exercise)")
    print("eight stories is about what you can rehearse well; the goal is two options for every question, so a loop can ask the same kind twice")
