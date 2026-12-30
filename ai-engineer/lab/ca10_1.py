# Purpose: 1,400 tables after ten years, among them “orders_final2” and “copy_ravi”. Which one is the right one for a question? Searched with five kinds of knowledge about the tables: names, + columns, + a sentence of description, + which ones are really used and checked, + a question they've answered before.
import math, numpy as np
from bi import LOG, REAL, catalogue
from lab import embed
if __name__ == "__main__":
    T = catalogue(); Q = embed([q for *_, q in REAL], kind="query"); want = [f"mart.{n}" for n, *_ in REAL]; name = lambda t: t[0].replace(".", " ").replace("_", " ")
    used = np.array([math.log1p(t[4]) / math.log1p(4000) for t in T]); sure = np.array([float(t[5]) for t in T])
    def score(V, bonus=0.): S = Q @ V.T + bonus; R = np.argsort(-S, 1); at = [[T[i][0] for i in r].index(w) for r, w in zip(R, want)]; return sum(a == 0 for a in at), sum(a < 5 for a in at), R
    N, C, D = (embed([f(t) for t in T]) for f in (name, lambda t: f"{name(t)}: {t[3]}", lambda t: f"{name(t)}. {t[2] or 'no description'}. Columns: {t[3]}"))
    E = embed([f"{name(t)}. {t[2] or 'no description'}. Columns: {t[3]}" + (f". Answered: {LOG[i]}" if i < len(LOG) else "") for i, t in enumerate(T)]); print(f"{len(T):,} tables, {sum(not t[2] for t in T):,} without a description, {sum(t[4] < 5 for t in T):,} hardly ever used\n\nknown about the tables          | right one first | among the first 5")
    for n, V, b in (("only the name", N, 0.), ("name + columns", C, 0.), ("+ a sentence of description", D, 0.), ("+ how often used, checked", D, .12 * used + .08 * sure), ("+ a question it has answered", E, .12 * used + .08 * sure)): a, k, R = score(V, b); print(f"{n:31} | {a:9} of 12 | {k:11} of 12")
    print(f"\n“{REAL[0][3]}”"); [print(f"   {n:14} {', '.join(T[i][0] for i in score(V, b)[2][0, :3])}") for n, V, b in (("description:", D, 0.), ("+ usage:", D, .12 * used + .08 * sure), ("+ question:", E, .12 * used + .08 * sure))]
