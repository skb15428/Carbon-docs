# Purpose: solution to the exercise: a counter for “payments and rupees in the last ten minutes” that copes with late and doubled reports and needs a fixed amount of memory. Small buckets instead of every single payment.
class Window:
    def __init__(s, seconds=600, buckets=60, late=120): s.w, s.b, s.late = seconds, seconds / buckets, late; s.B, s.ids, s.now = {}, {}, 0.
    def add(s, id, t, amount):          # → False: known already, or too late
        s.now = max(s.now, t); k = int(t // s.b)
        if id in s.ids or t < s.now - s.w - s.late: return False
        s.ids[id] = t; n, a = s.B.get(k, (0, 0.)); s.B[k] = (n + 1, a + amount); s._clean(); return True
    def _clean(s):
        old = s.now - s.w - s.late
        if len(s.B) > (s.w + s.late) / s.b + 2: s.B = {k: v for k, v in s.B.items() if (k + 1) * s.b > old}
        if len(s.ids) > 64 and min(s.ids.values()) < old: s.ids = {i: t for i, t in s.ids.items() if t >= old}
    def ask(s, at):          # the last `seconds` before `at`; the oldest bucket counts in part
        lo = at - s.w; n = a = 0.
        for k, (c, m) in s.B.items():
            x, y = k * s.b, (k + 1) * s.b
            if y <= lo or x > at: continue
            f = min(1., (y - lo) / s.b); n += c * f; a += m * f
        return n, a
if __name__ == "__main__":
    import random
    r = random.Random(0); T = sorted(r.uniform(0, 7200) for _ in range(5000)); E = [(i, t, r.uniform(50, 900), t + (r.uniform(0, 100) if r.random() < .06 else 0)) for i, t in enumerate(T)]; E += r.sample(E, 100); E.sort(key=lambda e: e[3]); w = Window(); worst = 0.; no = 0
    for j, (i, t, a, arr) in enumerate(E):
        no += not w.add(i, t, a)
        if j % 50 == 49 and arr > 700: true = {i: a for i, t, a, x in E[:j + 1] if arr - 600 < t <= arr}; n, s = w.ask(arr); worst = max(worst, abs(n - len(true)) / len(true))
    print(f"5,000 payments, 6% late, 100 doubled: {no} thrown out, largest mistake {worst:.1%}, {len(w.B)} buckets in memory instead of {len(true)} payments"); assert no == 100 and worst < .02 and len(w.B) <= 75
    v = Window(60, 6, 10); assert v.add("a", 100, 5) and not v.add("a", 100, 5) and v.add("b", 95, 7) and v.ask(100) == (2, 12.) and not v.add("c", 20, 1); v.add("d", 158, 1); assert v.ask(158)[0] < 3 and v.ask(300) == (0, 0); print("everything right")
