# Purpose: planner, worker and checker against one single agent. Everybody's answers are real, the same tiny model, the same 120 sums. And, which is mostly left out: for the same number of tokens. What could one agent do with them?
from collections import Counter
from math import comb
from tasks import again, cheap, dear, make, number, tokens
from team import team
def vote(x): V = [cheap(x)["text"], *again(x)]; n = Counter(number(t) for t in V); a, k = n.most_common(1)[0]; return a if k > 1 else number(V[0]), sum(tokens(t) for t in V)
def ways(x): c, d = cheap(x), dear(x); v, t = vote(x); w, m, _ = team(x, checker=False); a, n, _ = team(x); return {"one agent, brief": (number(c["text"]), c["n"]), "one agent, three attempts + vote": (v, t), "team: planner, worker": (w, m), "team: planner, worker, checker": (a, n), "one agent, thinks for long": (number(d["text"]), d["n"])}
if __name__ == "__main__":
    X = make(); R = [ways(x) for x in X]; N = list(R[0]); ok = {n: [r[n][0] == x["want"] for r, x in zip(R, X)] for n in N}; print("120 sums, real answers\n\nway                              | right | tokens written | steps 1 · 2 · 3 · 4, right of 30 each")
    for n in N: print(f"{n:33}| {sum(ok[n]) / 120:5.0%} | {sum(r[n][1] for r in R) / 120:14.0f} | " + " · ".join(str(sum(o for o, x in zip(ok[n], X) if x["level"] == l)) for l in (1, 2, 3, 4)))
    def against(a, b): u, d = sum(p and not q for p, q in zip(ok[a], ok[b])), sum(q and not p for p, q in zip(ok[a], ok[b])); k = u + d; return u, d, min(1., 2 * sum(comb(k, i) for i in range(max(u, d), k + 1)) / 2 ** k) if k else 1.
    t = "team: planner, worker, checker"; print("\nthe team against … (only the sums where they differ)"); [print(f"   {n:33} team better {u:2}, worse {d:2}, by chance: {p:.0%}") for n in N if n != t for u, d, p in [against(t, n)]]
    C = [team(x) for x in X]; W = [team(x, checker=False) for x in X]; ch = [i for i, c in enumerate(C) if c[2]]; print(f"\nthe checker changed {len(ch)} answers: {sum(C[i][0] == X[i]['want'] and W[i][0] != X[i]['want'] for i in ch)} put right, {sum(W[i][0] == X[i]['want'] and C[i][0] != X[i]['want'] for i in ch)} spoiled, {sum(C[i][0] != X[i]['want'] and W[i][0] != X[i]['want'] for i in ch)} wrong before and after")
