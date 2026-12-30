# Purpose: does every question need the dear model? 120 sums from the shop, from one step to four, each solved in two ways: briefly (cheap) and after long thinking (dear). Who gets what right, and what would a clairvoyant save who knows beforehand what's enough?
from tasks import cheap, dear, make
if __name__ == "__main__":
    X = make(); C, D = [cheap(x) for x in X], [dear(x) for x in X]; print("steps | brief: right, tokens | long: right, tokens | long helps")
    for l in (1, 2, 3, 4): I = [i for i, x in enumerate(X) if x["level"] == l]; print(f"{l:5} | {sum(C[i]['ok'] for i in I) / 30:12.0%}, {sum(C[i]['n'] for i in I) / 30:6.0f} | {sum(D[i]['ok'] for i in I) / 30:11.0%}, {sum(D[i]['n'] for i in I) / 30:6.0f} | {sum(D[i]['ok'] and not C[i]['ok'] for i in I)} of 30, spoils {sum(C[i]['ok'] and not D[i]['ok'] for i in I)}")
    c, d = sum(x["n"] for x in C) / 120, sum(x["n"] for x in D) / 120; print(f"\nway                       | right | tokens per question"); rows = [("all brief", [1] * 120), ("all long", [0] * 120), ("steps 1 and 2 brief", [x["level"] < 3 for x in X]), ("clairvoyant", [a["ok"] or not b["ok"] for a, b in zip(C, D)])]
    for n, B in rows: print(f"{n:26}| {sum((C if b else D)[i]['ok'] for i, b in enumerate(B)) / 120:5.0%} | {sum((C if b else D)[i]['n'] for i, b in enumerate(B)) / 120:5.0f}")
