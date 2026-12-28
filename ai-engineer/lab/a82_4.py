# Purpose: 24 features, one window is enough for about three. The agent has to go on over many sessions, and each begins without memory. Compares what it leaves behind for the next one. A simulation with assumed probabilities (in the first lines), 2,000 projects each.
import random
N, STEPS = 24, 40                                                             # features; steps per session. One feature costs 10 to 16 steps
def project(notes, feature_list, one_at_a_time, clean_end, r, most=60):
    done, broken, wasted, s = set(), False, 0, 0
    for s in range(1, most + 1):
        left = STEPS - (3 if notes else 10)                                   # finding out where we are: read the notes, or puzzle it out from the code
        if broken: left -= 6 if notes else 10; broken = False                 # first repair what the last session left half done
        while left > 0:
            if not feature_list and len(done) > N / 2 and r.random() < .12: return s, len(done), wasted      # "looks finished to me": the end, too early
            if len(done) == N: return s, N, wasted
            again = not feature_list and r.random() < (.10 if notes else .30) and done                        # does something that exists already
            cost = r.randint(10, 16) * (1.25 if not one_at_a_time else 1)      # several at once: more to think about
            if cost > left:
                broken = not clean_end; wasted += left; break                # window full in the middle of it. A clean end: throw away or save as a commit
            left -= cost
            if again: wasted += cost
            else: done.add(len(done))
    return s, len(done), wasted
print(f"{'left behind for the next session':46} sessions | finished features of {N} | steps for nothing")
for name, kw in (("nothing, only the code", (0, 0, 0, 0)), ("+ progress notes", (1, 0, 0, 0)), ("+ list of all features with yes/no", (1, 1, 0, 0)), ("+ one after the other", (1, 1, 1, 0)), ("+ commit after each, clean at the end", (1, 1, 1, 1))):
    r = random.Random(1); R = [project(*kw, r) for _ in range(2000)]; m = lambda i: sum(x[i] for x in R) / len(R); print(f"{name:46} {m(0):8.1f} | {m(1):26.1f} | {m(2):10.0f}")
