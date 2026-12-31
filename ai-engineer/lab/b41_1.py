# Purpose: step 1: ownership, conflict, failure and influence stories, measured the way an interviewer hears them: words per part, the share spent on what you did, "I" against "we", a number in the result, and spoken length. A weak and a strong telling of the same ownership story first.
from stories import STORIES, check
WEAK = {"S": "We had an agent that did refunds and there was an issue with some payments.", "T": "", "A": "We looked into it and added some checks, and the team fixed the prompt.", "R": "After that it worked much better.", "L": ""}
def show(name, s):
    c = check(s); print(f"{name:26}{c['words']:6}{c['seconds']:6}s{c['action share']:8.0%}{c['I']:4}/{c['we']:<3}{'yes' if c['number in result'] else 'no':>6}{'yes' if c['lesson'] else 'no':>7}")
print(f"{'story':26}{'words':>6}{'spoken':>7}{'action':>8}{'I/we':>8}{'number':>6}{'lesson':>7}")
show("ownership, told weakly", WEAK)
for k in ("approval gap", "staged launch", "4-bit merge", "shared eval set"): show(f"{k} ({STORIES[k]['from'].split()[0]})", STORIES[k])
print("\nwhat changed between the two ownership tellings:")
w, s = check(WEAK), check(STORIES["approval gap"])
print(f"  'I' in the task and action: {w['I']} → {s['I']};  'we': {w['we']} → {s['we']};  action share {w['action share']:.0%} → {s['action share']:.0%};  a number in the result: {w['number in result']} → {s['number in result']}")
print(f"  the strong one takes {s['seconds']} s; aim for 60 to 120 s, with at least half of it on what you did, and let the follow-ups add the rest")
