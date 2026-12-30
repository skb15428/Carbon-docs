# Purpose: solution to the exercise: are two results the same? Rows in another order don't matter (unless the question asked for an order), nor do column names, 0.004 of a rupee or 3 instead of 3.0. A missing row does, and so does one that's there twice.
from collections import Counter
def tidy(v, places=2): return round(float(v), places) if isinstance(v, (int, float)) and not isinstance(v, bool) else v if v is None else str(v).strip()
def same(a, b, ordered=False, places=2):
    if len(a) != len(b): return False, f"{len(a)} rows instead of {len(b)}"
    A, B = [[tuple(tidy(v, places) for v in r) for r in x] for x in (a, b)]
    if A and len(A[0]) != len(B[0]): return False, f"{len(A[0])} columns instead of {len(B[0])}"
    if ordered: i = next((i for i, (x, y) in enumerate(zip(A, B)) if x != y), None); return (True, "same") if i is None else (False, f"row {i + 1} differs: {A[i]} / {B[i]}")
    d = Counter(A) - Counter(B); return (False, f"not among the right ones: {next(iter(d))}") if d else (True, "same")
if __name__ == "__main__":
    G = [("Pune", 3, 120.0), ("Delhi", 2, 80.5)]
    for n, x, o in (("other order", G[::-1], False), ("other order, but it was asked for", G[::-1], True), ("rounding", [("Pune", 3.0, 120.004), ("Delhi", 2, 80.5)], False), ("a row missing", G[:1], False), ("one row twice instead", [G[0], G[0]], False), ("one column more", [r + (1,) for r in G], False)): print(f"{n:34} → {same(x, G, o)}")
    assert same(G[::-1], G)[0] and not same(G[::-1], G, True)[0] and not same([G[0], G[0]], G)[0] and same([], [])[0]
