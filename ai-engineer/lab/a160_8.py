# Purpose: 45 minutes, eight things to show. Three candidates with the same knowledge divide them differently. Every area brings a lot at the beginning and little later. Who gets how many points?
from math import exp
AREA = {"users, task, cost of errors": (15, 4), "quality bar": (12, 3), "simplest baseline": (8, 2), "data and context": (15, 5), "model and architecture": (18, 7), "evals, safety, cost": (17, 6), "scaling and failure": (10, 4), "his questions, depth": (15, 6)}          # points; minutes until two thirds of them are shown
def points(plan): return sum(p * (1 - exp(-m / t)) for (p, t), m in zip(AREA.values(), plan))
def best(total=45):          # always give the next half minute to where it brings most
    m = [0.] * len(AREA)
    for _ in range(total * 2): i = max(range(len(m)), key=lambda i: points(m[:i] + [m[i] + .5] + m[i + 1:])); m[i] += .5
    return m
if __name__ == "__main__":
    P = {"draws at once": (1, 0, 0, 6, 28, 3, 5, 2), "asks for 15 minutes": (15, 5, 1, 6, 12, 3, 1, 2), "with a plan": (5, 4, 2, 6, 9, 8, 5, 6), "(calculated optimum)": best()}
    print("minutes for".ljust(29) + "".join(f"{n:>22}" for n in P)); [print(f"{a:29}" + "".join(f"{P[n][i]:22g}" for n in P)) for i, a in enumerate(AREA)]; print("points of 110".ljust(29) + "".join(f"{points(p):22.0f}" for p in P.values()))
