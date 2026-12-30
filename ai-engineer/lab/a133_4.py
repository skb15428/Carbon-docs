# Purpose: four ways of learning from the same questions: one right and one wrong passage with a distance (triplet), all the others in the group as wrong ones, small and large groups, and with hard negatives. Each time 40 steps.
import time
from finder import desk, exam, keep, show, train
from a133_2 import usable, written
from a133_3 import careful, mine
if __name__ == "__main__":
    D = desk(0) + usable(written()); from finder import Enc; H = careful(mine(Enc(), D), D)[0]; print(f"{len(D)} questions (108 with in-house words, the rest written by the model), 40 steps each\n\n{'':36}| in-house words | new combinations | 55 ordinary ones"); print(f"{'from the shelf':36}| {show(exam(Enc()))}")
    for n, name, kw in (("triplet: one right, one wrong", "trip", dict(loss="triplet")), ("groups of 6: 5 wrong ones", "g6", dict(B=6)), ("groups of 24: 23 wrong ones", "g24", dict(B=24)), ("groups of 24 + a hard one each", "g24h", dict(B=24, hard=H))): m = keep(name, lambda m: train(m, D, steps=40, **kw)); print(f"{n:36}| {show(exam(m))}", flush=True)
