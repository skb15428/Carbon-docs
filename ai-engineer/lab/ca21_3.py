# Purpose: a judge model marks 5,000 answers for ₹500, people mark 200 for ₹10,000. The judge is mild and makes mistakes, the people are too few. Together they give a number that's both right and exact: what the judge says, corrected by how far it's off where people have looked as well.
import random
def world(seed, n=5000, k=200, true=.78, sees_good=.95, sees_bad=.62): r = random.Random(seed); T = [r.random() < true for _ in range(n)]; J = [r.random() < (sees_good if t else 1 - sees_bad) for t in T]; H = r.sample(range(n), k); return T, J, H          # T: really good? J: what the judge says; H: where people looked too
def mean(x): x = list(x); m = sum(x) / len(x); return m, (sum((a - m) ** 2 for a in x) / (len(x) - 1) / len(x)) ** .5
def ways(T, J, H):
    a = mean(map(float, J)); b = mean(float(T[i]) for i in H); d = mean(float(T[i]) - float(J[i]) for i in H); return {"judge alone, 5,000": a, "people alone, 200": b, "judge, corrected by people": (a[0] + d[0], (a[1] ** 2 + d[1] ** 2) ** .5)}          # (value, uncertainty)
if __name__ == "__main__":
    R = {}; N = 1000
    for s in range(N):
        T, J, H = world(s); t = sum(T) / len(T)
        for k, (m, e) in ways(T, J, H).items(): R.setdefault(k, []).append((m, 1.96 * e, abs(m - t) <= 1.96 * e))
    print("really good: 78%; the judge recognises 95% of the good and 62% of the bad ones\n\nway                         | says  | ± points | truth lies inside")
    for k, v in R.items(): print(f"{k:28}| {sum(a for a, *_ in v) / N:.1%} | {sum(b for _, b, _ in v) / N * 100:8.1f} | {sum(c for *_, c in v) / N:.0%}")
    need = lambda e: .78 * .22 * (1.96 / e) ** 2; e = sum(b for _, b, _ in R["judge, corrected by people"]) / N; print(f"\nfor the same ±{e * 100:.1f} people alone would have to mark {need(e):.0f} instead of 200")
    good = lambda s: (lambda w: ways(*w)["judge, corrected by people"][1])(world(s, sees_good=.96, sees_bad=.9)); g = sum(good(s) for s in range(300)) / 300 * 1.96; print(f"with a better judge (96 and 90%): ±{g * 100:.1f}, as good as {need(g):.0f} people's marks")
