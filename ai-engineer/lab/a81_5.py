# Purpose: one agent or a team? Counts tokens and time for a task with n independent parts, if every part needs r rounds of tools; one agent carries everything along, a team starts each helper with a fresh context. And what if the parts are not independent and the helpers have to ask each other?
START, STEP, RESULT, OUT, SEC = 4000, 1200, 300, 200, 4                     # tokens: rules and tools; new per round; result of a helper; written per round. Seconds per round
def one(n, r): k = n * r; return k * START + STEP * k * (k - 1) // 2, k * OUT, k * SEC
def team(n, r, talk=0):                                                      # talk: extra rounds in which a helper gets the state of the others
    h = r + talk; read = n * (h * START + STEP * h * (h - 1) // 2 + talk * n * RESULT) + 3 * START + n * RESULT * 2; return read, (n * h + 3) * OUT, (h + 3) * SEC
rs = lambda rd, w: rd * 80e-6 + w * 400e-6
print("parts × rounds | one agent: tokens      ₹    time | team: tokens      ₹    time | team, parts depend on each other")
for n, r in ((1, 5), (2, 5), (4, 5), (8, 5), (4, 15), (10, 10)):
    a, b, c = one(n, r), team(n, r), team(n, r, talk=r); f = lambda x: f"{x[0]:9,} {rs(*x[:2]):7.2f} {x[2]:5} s"; print(f"{n:5} × {r:<6} | {'':10}{f(a)} | {'':3}{f(b)} | {f(c)}")
