# Purpose: 1,200 tests take 14 minutes, and a few of them fail now and then for no reason. An agent that runs everything after every step waits all day, and one that takes every red light seriously repairs what isn't broken. We play 300 tasks.
import random
def play(select, check_flaky, tasks=300, seed=0, tests=1200, slow=14., steps=6, flaky=.0004):
    r = random.Random(seed); minutes = wasted = 0
    for _ in range(tasks):
        for s in range(steps):
            real = r.random() < .35; near = r.random() < .93          # something's really broken; the test that shows it is among those near the change
            minutes += .5 if select else slow; seen = real and (near or not select); false = r.random() < 1 - (1 - flaky) ** (40 if select else tests)
            if false and not seen:
                if check_flaky: minutes += .3          # run the red one three times, and once on the old state
                else: wasted += 1; minutes += 4          # “repairs” something that was fine
        if select: minutes += slow          # at the end everything once
    return minutes / tasks, wasted / tasks
if __name__ == "__main__":
    print("way                                           | minutes per task | needless repairs per task"); [print(f"{n:45} | {m:16.0f} | {w:.2f}") for n, a in {"all tests after every step": (0, 0), "all, red ones checked for chance": (0, 1), "only those near the change, all at the end": (1, 0), "near ones, all at the end, checked for chance": (1, 1)}.items() for m, w in [play(*a)]]
    print("\nwas it chance? run the red one 3 times now and 3 times on the old state. red-green-red → chance, put it on a list, don't touch it. red-red-red now, green-green-green before → that was you")
