# Purpose: four options, five criteria. Which one wins depends on the weights, and everybody has others. Instead of arguing about weights: 20,000 different ones at random. Which option wins how often, and which can be crossed out straight away?
import numpy as np
CRIT = ["solves the problem", "quickly there", "cheap to run", "low risk", "easy to look after"]
OPT = {"A do nothing (new FAQ page)": (2, 10, 10, 9, 10), "B assistant with the terms (RAG)": (8, 6, 7, 7, 6), "C fine-tuned model of our own": (7, 2, 6, 5, 2), "D buy a finished one": (6, 8, 4, 5, 8)}
S = np.array(list(OPT.values()), float); N = list(OPT)
def worse_everywhere(i): return [j for j in range(len(S)) if j != i and (S[j] >= S[i]).all() and (S[j] > S[i]).any()]
def wins(must=0, n=20_000, seed=0): w = np.random.default_rng(seed).dirichlet(np.ones(5), n); G = np.where(S[:, 0] >= must, w @ S.T, -1); return np.bincount(G.argmax(1), minlength=len(S)) / n          # must: whoever solves less of the problem isn't in the race
if __name__ == "__main__":
    print(f"{'option':34} | " + " | ".join(f"{c.split()[0]:6}" for c in CRIT)); [print(f"{n:34} | " + " | ".join(f"{int(x):6}" for x in s)) for n, s in zip(N, S)]
    for i, n in enumerate(N): j = worse_everywhere(i); print(f"\ncross out {n[0]}: {N[j[0]][0]} is at least as good in everything" if j else "", end="")
    a, b = wins(), wins(6); print("\n\nwins with … of all weightings       | everybody in the race | only those that solve at least 6 of 10"); [print(f"{n:35} | {x:21.0%} | {y:.0%}") for n, x, y in zip(N, a, b)]
    print("\nin a table with weights “do nothing” nearly always wins: it's cheap, quick and without risk. So solving the problem isn't a weight but a condition. After that B wins in three of four cases; D only for those to whom speed and little care matter most. Write exactly that sentence into the doc")
