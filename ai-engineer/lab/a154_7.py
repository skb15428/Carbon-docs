# Purpose: what language models bring to recommendation. 1) Codes with a meaning: each product gets three small numbers from its text, similar ones begin alike, and a new product has its code at once; a model can then “write” the next product. 2) A wish in words instead of clicks.
import numpy as np
from lab import embed
from market import Market
def kmeans(X, k, seed=0, rounds=25):
    r = np.random.default_rng(seed); C = X[r.choice(len(X), k, replace=False)].copy()
    for _ in range(rounds): a = ((X[:, None] - C[None]) ** 2).sum(-1).argmin(1); C = np.array([X[a == j].mean(0) if (a == j).any() else X[r.integers(len(X))] for j in range(k)])
    return C, a
def codes(E, levels=3, k=16):          # first number: the rough area; second: what's left over after that; third: the rest
    R, books, out = E.copy(), [], []
    for l in range(levels): C, a = kmeans(R, k, l); books.append(C); out.append(a); R = R - C[a]
    return np.array(out).T, books
def code_of(e, books):
    out = []
    for C in books: j = int(((C - e) ** 2).sum(1).argmin()); out.append(j); e = e - C[j]
    return tuple(out)
if __name__ == "__main__":
    M = Market(); names = sorted(set(M.text)); E = embed(names); Z, books = codes(E); show = lambda z: "-".join(f"{x:02}" for x in z); a = names.index("copper kettle for one person"); near = [i for i in range(len(names)) if tuple(Z[i][:2]) == tuple(Z[a][:2]) and i != a]
    print("code       | product"); [print(f"{show(Z[i])}   | {names[i]}") for i in [a] + near[:4] + [names.index("bamboo chopping board for camping")]]
    n = "copper kettle with a whistle, for two people"; print(f"\nnew today: “{n}” → {show(code_of(embed([n])[0], books))}, before anybody has bought it"); print(f"{len(names)} products, {len(set(map(tuple, Z)))} different codes with only 3 × 16 “words”")
    for w in ("something to weigh flour with, for a beginner", "I want to press oranges, we're a big family", "a present for my father who sleeps in a tent all summer and loves tea"): s = E @ embed([w], kind="query")[0]; print(f"\n“{w}”\n   →", "; ".join(names[i] for i in np.argsort(-s)[:3]))
