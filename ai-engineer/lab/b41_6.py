# Purpose: exercise: close the story bank's gaps honestly. Add a theme to a story only where the story really contains it (the 4-bit merge was also being wrong; the staged launch was also prioritising; the shared eval set had a lead who objected; the small dev set was a failure of method), then count again.
from stories import STORIES
import b41_5 as base
ADD = {"4-bit merge": ("wrong", "I assumed the merge would keep the fine-tune, and the scores showed I was wrong"),
       "staged launch": ("priority", "the deadline against the dropped facts: I chose what to launch first"),
       "shared eval set": ("conflict", "two teams' changes undid each other, and a lead objected to the check"),
       "small dev set": ("failure", "the method failed: the dev set couldn't tell the options apart")}
for k, (t, why) in ADD.items(): STORIES[k]["themes"].add(t); print(f"  {k:16} + {t:9} because {why}")
can = {q: [k for k, s in STORIES.items() if t in s["themes"]] for q, t in base.Q.items()}
print(f"after: questions with only one story: {sum(len(v) == 1 for v in can.values())}; with two or more: {sum(len(v) >= 2 for v in can.values())} of {len(can)}")
print("no new stories were needed: the facts were already in them, the tags weren't")
