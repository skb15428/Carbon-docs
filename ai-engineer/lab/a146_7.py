# Purpose: solution to the exercise: old against new on the same cases: better, worse, which group loses, what else changes, and one sentence as a verdict.
from collections import defaultdict
def compare(rows, lose=.05):          # rows: (group, old right, new right, old words, new words)
    G = defaultdict(lambda: [0, 0, 0]); w = l = 0
    for g, o, n, *_ in rows: G[g][0] += 1; G[g][1] += o; G[g][2] += n; w += n and not o; l += o and not n
    worse = [g for g, (k, o, n) in G.items() if k >= 20 and n / k < o / k - lose]; length = sum(r[4] for r in rows) / sum(r[3] for r in rows)
    verdict = "stop: " + ", ".join(worse) + " gets worse" if worse else "stop: more losses than wins" if l > w else "on to the shadow test" if w - l > 2 * (w + l) ** .5 else "no certain difference: only move if there's another reason"
    return dict(wins=w, losses=l, length=round(length, 2), verdict=verdict)
if __name__ == "__main__":
    mk = lambda g, n, oo, nn: [(g, i < oo, i >= n - nn, 20, 34) for i in range(n)]
    A = compare(mk("orders", 200, 180, 190) + mk("angry", 40, 32, 24)); B = compare(mk("orders", 200, 170, 194) + mk("angry", 40, 30, 32)); C = compare(mk("orders", 200, 180, 181)); [print(x) for x in (A, B, C)]; assert "angry" in A["verdict"] and B["verdict"].startswith("on to") and C["verdict"].startswith("no certain")
