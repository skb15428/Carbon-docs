# Purpose: do it yourself in one day, or let Leela do it in three and spend half a day helping? In the first week it's madness. When does it turn round, and what happens if you always jump in?
def weeks(kind, n=26):
    L, out = 0., []          # L: how much Leela can do, 0 to 1; per week there are 5 such tasks
    for w in range(1, n + 1):
        if kind == "do it myself": mine, done = 5., 5.; L += .002
        elif kind == "give it away and jump in after a day": mine, done = 5. * (.4 + .5 * (1 - L)), 5.; L += (1 - L) * .02
        else: mine, done = 5. * (.45 * (1 - L) + .08), 5. * (.55 + .45 * L); L += (1 - L) * .11          # questions instead of answers, one look at the plan, one at the end
        out.append((mine, done, L))
    return out
if __name__ == "__main__":
    print("week | your days, do it yourself | jump in | questions, plan, end | Leela can do")
    A, B, C = (weeks(k) for k in ("do it myself", "give it away and jump in after a day", "teach")); [print(f"{w:4} | {A[w - 1][0]:25.1f} | {B[w - 1][0]:7.1f} | {C[w - 1][0]:20.1f} | {C[w - 1][2]:.0%}   (jump in: {B[w - 1][2]:.0%})") for w in (1, 4, 8, 13, 26)]
    s = lambda X: sum(x[0] for x in X); print(f"\nyour days in half a year: {s(A):.0f}, {s(B):.0f}, {s(C):.0f}. Tasks finished: {sum(x[1] for x in A):.0f}, {sum(x[1] for x in B):.0f}, {sum(x[1] for x in C):.0f}"); print("whoever jumps in pays for both: his own time and that she never learns it")
