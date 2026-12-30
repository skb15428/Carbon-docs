# Purpose: quality, waiting time, cost: you can't have all three. From nine variants we strike out those that another one beats in everything. Among the rest nobody is “the best”: it depends on the job, and we let three jobs choose.
V = {"small": (.86, .7, .05), "small, thinks": (.92, 4.0, .16), "medium": (.93, 1.8, .21), "medium, own prompt twice + vote": (.94, 3.7, .43), "medium, thinks": (.955, 7.5, .52), "large": (.952, 3.2, 1.10), "large, thinks": (.981, 19.0, 2.40), "small first, large if unsure": (.945, 2.1, .29), "own on 2 cards": (.90, 1.2, .60)}          # right, p95 in s, ₹ per question
def beats(a, b): return a[0] >= b[0] and a[1] <= b[1] and a[2] <= b[2] and a != b
JOBS = {"chat with customers (≤ 3 s, ≤ ₹1)": (0, 3, 1), "check contracts overnight (≥ 98%)": (.98, 999, 99), "help while typing (≤ 1 s, ≤ ₹0.10)": (0, 1, .10), "answer with sources (≥ 95%, ≤ 8 s)": (.95, 8, 99)}
def pick(q, s, c): ok = {n: v for n, v in V.items() if v[0] >= q and v[1] <= s and v[2] <= c}; return (min(ok, key=lambda n: ok[n][2]) if q else max(ok, key=lambda n: ok[n][0])) if ok else None
if __name__ == "__main__":
    for n, v in V.items(): b = [m for m, w in V.items() if beats(w, v)]; print(f"{n:32} {v[0]:.1%}  {v[1]:4} s  ₹{v[2]:.2f}   {'✗ beaten by “' + b[0] + '”' if b else ''}")
    print(); [print(f"{j:38} → {pick(*l)}") for j, l in JOBS.items()]
