# Purpose: an assembly line: the first card has layers 1 to 20, the second 21 to 40 … While the first group of examples is being worked on, the others wait: the bubble. We draw the timetable and see how small portions shrink the bubble.
def plan(P, M):          # P stations, M portions; the way there and back, each station does one thing at a time; the way back has priority (1F1B)
    done_f, done_b, free, T, row = {}, {}, [0] * P, 0, [[] for _ in range(P)]; todo = {("F", p, m) for p in range(P) for m in range(M)} | {("B", p, m) for p in range(P) for m in range(M)}
    while todo:
        now = []
        for p in range(P):
            ready = [("B", p, m) for m in range(M) if ("B", p, m) in todo and (p, m) in done_f and (p == P - 1 or (p + 1, m) in done_b)] + [("F", p, m) for m in range(M) if ("F", p, m) in todo and (p == 0 or (p - 1, m) in done_f) and sum((p, k) in done_f and (p, k) not in done_b for k in range(M)) < P - p + 0]
            if ready: now.append(ready[0])
        for p in range(P): j = next((n for n in now if n[1] == p), None); row[p].append("·" if not j else str(j[2] + 1) if j[0] == "F" else "abcdefghijklmnop"[j[2]])
        for k, p, m in now: todo.remove((k, p, m)); (done_f if k == "F" else done_b)[p, m] = T
        T += 1
    return row, 1 - 2 * P * M / (P * T)
if __name__ == "__main__":
    for M in (1, 4): R, b = plan(4, M); print(f"4 stations, {M} portion{'s' if M > 1 else ''} (numbers: there, letters: back, · = waiting)"); [print(f"   card {i + 1}: {' '.join(r)}") for i, r in enumerate(R)]; print(f"   waiting: {b:.0%}\n")
    print("waiting with | " + " | ".join(f"{m:2} portions" for m in (1, 4, 8, 16))); [print(f"{p:2} stations  | " + " | ".join(f"{plan(p, m)[1]:11.0%}" for m in (1, 4, 8, 16))) for p in (2, 4, 8)]; print("\nformula: (stations − 1) ÷ (portions + stations − 1), e.g. 3 ÷ 11 =", f"{3 / 11:.0%}")
