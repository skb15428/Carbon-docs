# Purpose: solution to the exercise: a coach that reads along while the model learns: gives the learning rate for each step, keeps the best state so far, and stops when nothing's gained any more or when it explodes. Tested on the four real curves of this page.
class Coach:
    def __init__(s, steps, peak=1e-2, warm=.05, patience=2): s.steps, s.peak, s.warm, s.patience, s.best, s.at, s.bad = steps, peak, max(1, int(steps * warm)), patience, float("inf"), None, 0
    def rate(s, i): return s.peak * (i / s.warm if i < s.warm else (s.steps - i) / (s.steps - s.warm))          # climb gently, then fall in a straight line to 0
    def look(s, step, train, val):          # what to do after this measurement
        if val != val or train != train: return f"stop: exploded. Back to step {s.at}, learning rate ÷ 10"
        if val < s.best * .98: s.best, s.at, s.bad = val, step, 0; return "save"
        s.bad += 1; return f"stop: nothing gained for {s.bad} looks. Take step {s.at} ({s.best:.3f})" if s.bad > s.patience else "go on"
CURVES = {"healthy": ([5.173, .409, .265, .152, .105, .054], [5.159, .421, .220, .147, .098, .062]), "too large": ([3.817, 4.216, 3.186, 3.279, float("nan")], [3.825, 4.184, 3.186, 3.291, float("nan")]), "60 examples": ([5.172, .102, .046, .004, .009, .002], [5.159, .849, .944, 1.241, 1.425, 1.330])}
if __name__ == "__main__":
    for n, (T, V) in CURVES.items():
        c = Coach(500); print(f"{n}:")
        for i, (t, v) in enumerate(zip(T, V)):
            a = c.look(i * 100, t, v); print(f"   step {i * 100:3}  training {t:.3f}  new {v:.3f}  → {a}")
            if a.startswith("stop"): break
    c = Coach(400, warm=.05); print("learning rate at step 0, 10, 20, 200, 400:", [round(c.rate(i), 5) for i in (0, 10, 20, 200, 400)])
    assert c.rate(20) == 1e-2 and c.rate(400) == 0 and Coach(10).look(1, float("nan"), 1).startswith("stop")
