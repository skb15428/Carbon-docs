# Purpose: one agent or several? Two forces pull: with several everyone has a small, clean context. In return something gets lost at every hand-over. We calculate both for jobs with 1 to 12 parts, once independent, once connected. Tokens as in topic 81.
START, STEP, RESULT, OUT, R = 4000, 1200, 300, 200, 5          # rules and tools; new per round; a helper's result; written per round; rounds per part
rs = lambda read, write: read * 80e-6 + write * 400e-6
def one(n): k = n * R; ctx = [START + STEP * R * (i + 1) for i in range(n)]; ok = 1.; [ok := ok * (.985 - .02 * max(0, c - 30_000) / 10_000) for c in ctx]; return rs(k * START + STEP * k * (k - 1) // 2, k * OUT), ok          # above 30,000 tokens it starts to overlook things
def team(n, linked):
    h = R * (2 if linked else 1); talk = R if linked else 0; read = n * (h * START + STEP * h * (h - 1) // 2 + talk * n * RESULT) + 3 * START + n * RESULT * 2
    return rs(read, (n * h + 3) * OUT), (.985 * .99) ** n * (.93 ** (n - 1) if linked else 1)          # 1% lost per hand-over with a form; connected parts: 7% per part somebody didn't know what another one had decided
if __name__ == "__main__":
    print("parts | one agent       | team, independent parts | team, connected parts"); [print(f"{n:5} | ₹{one(n)[0]:6.2f}  {one(n)[1]:4.0%}   | ₹{team(n, 0)[0]:6.2f}  {team(n, 0)[1]:4.0%}           | ₹{team(n, 1)[0]:6.2f}  {team(n, 1)[1]:4.0%}") for n in (1, 2, 4, 6, 8, 12)]
    p = next(n for n in range(1, 30) if team(n, 0)[0] < one(n)[0]); q = next(n for n in range(1, 30) if team(n, 0)[1] > one(n)[1]); print(f"\nindependent: the team is cheaper from {p} parts on and better from {q}. Connected: worse from 2 parts on"); print("so the question isn't “how many roles?” but “can the parts be done without knowing about each other?”")
