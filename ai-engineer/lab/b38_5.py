# Purpose: the exercise. A Leitner box schedule for the 100 drills: a question you get right moves to a box you see less often (1, 2, 4, 8, then 16 days), a miss sends it back to box 1. Simulated for 21 days with made-up chances of knowing each answer, to see the daily load and how many reach the last box.
import random
from b38_1 import D
GAP = [1, 2, 4, 8, 16]
def due(state, day): return [q for q, (box, next_day) in state.items() if next_day <= day]             # use this with your own results
def answer(state, q, right, day):
    box = min(state[q][0] + 1, 4) if right else 0; state[q] = (box, day + GAP[box])
R = random.Random(5); know = {i: R.uniform(.5, .95) for i in range(len(D))}       # made up: how likely you are to know each one today, rising as you practise
state = {q: (0, 0) for q in know}; load = []
for day in range(21):
    todo = due(state, day); load.append(len(todo))
    for q in todo:
        ok = R.random() < know[q]; answer(state, q, ok, day); know[q] = min(.99, know[q] + (.05 if ok else .1))
top = sum(b == 4 for b, _ in state.values())
print("questions due each day: " + " ".join(map(str, load)))
print(f"21 days: {sum(load)} reviews, {sum(load) * 30 / 60:.0f} minutes at 30 s each (a median of {sorted(load)[10]} a day); {top} of 100 in the last box (16-day gap)")
print(f"first day: all {load[0]}; in the third week {sum(n < 20 for n in load[14:])} of 7 days had under 20, because known answers come back less often")
