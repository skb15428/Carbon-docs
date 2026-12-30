# Purpose: 1,000 test cars film with eight cameras. All of it can't leave the car: the connection at home manages 10 GB a night. What does the car keep? Chance, hard braking, the model's doubts, or a request from headquarters?
import numpy as np
HOURS, CARS = 2., 1000; RAW = 8 * 2.4e6 * 1.5 * 30 * 3600 / 1e12; COMP = 8 * 6e6 / 8 * 3600 / 1e9          # TB an hour uncompressed; GB an hour as video with 6 Mbit/s per camera
#      kind of situation     per hour, hard braking, model unsure, two systems disagree, recognised by the request
EVENT = {"somebody cuts in": (2.0, .25, .10, .15, .0), "roadworks": (.5, .02, .35, .30, .75), "person between cars": (.25, .15, .30, .35, .60), "cow on the road": (.02, .30, .45, .50, .85), "lost load": (.006, .35, .50, .65, .70), "wrong-way driver": (.002, .60, .25, .70, .55)}
def night(rule, r, clip=20, gb=10):          # what a car takes home in a night: clips of 20 seconds
    n = int(gb / (COMP * clip / 3600)); E = [(k, *(r.random(4) < np.array(v[1:]))) for k, v in EVENT.items() for _ in range(r.poisson(v[0] * HOURS))]; T = int(HOURS * 3600 / clip); noise = {"brake": r.poisson(1.5 * HOURS), "unsure": r.poisson(14 * HOURS), "differ": r.poisson(6 * HOURS), "ask": r.poisson(3 * HOURS)}; got = []
    if rule == "chance": return [e[0] for e in E if r.random() < n / T], [e[0] for e in E]
    use = {"hard braking": [("brake", 1, n)], "the model's unsure": [("unsure", 2, n)], "two systems disagree": [("differ", 3, n)], "request: looks like …": [("ask", 4, n)], "a bit of everything": [("ask", 4, n * 3 // 10), ("differ", 3, n * 3 // 10), ("brake", 1, n * 2 // 10), ("unsure", 2, n // 10)]}[rule]; left = n; have = set()
    for name, col, quota in use:
        hits = [i for i, e in enumerate(E) if e[col] and i not in have]; pool = hits + [None] * noise[name]; take = r.permutation(len(pool))[:quota]; new = {pool[t] for t in take} - {None}; have |= new; left -= len(take)
    rest = left / T; have |= {i for i in range(len(E)) if i not in have and r.random() < rest}; return [E[i][0] for i in have], [e[0] for e in E]          # what's left over: by lot
if __name__ == "__main__":
    print(f"one car: {RAW:.1f} TB an hour raw, {COMP:.0f} GB as video; {CARS} cars × {HOURS:.0f} h = {COMP * HOURS * CARS / 1000:.0f} TB a day, {COMP * HOURS * CARS * 365 / 1e6:.0f} PB a year. Home comes 10 GB of {COMP * HOURS:.0f} = {10 / COMP / HOURS:.0%}\n"); r = np.random.default_rng(0)
    print("what comes home of …            | " + " | ".join(EVENT))
    for w in ("chance", "hard braking", "the model's unsure", "two systems disagree", "request: looks like …", "a bit of everything"): N = [night(w, r) for _ in range(20_000)]; C, A = [k for a, _ in N for k in a], [k for _, b in N for k in b]; print(f"{w:32}| " + " | ".join(f"{C.count(k) / A.count(k):{len(k)}.0%}" for k in EVENT))
    print("\nhow often does it happen in the whole fleet, per day: " + ", ".join(f"{k} {v[0] * HOURS * CARS:,.0f}" for k, v in EVENT.items()))
