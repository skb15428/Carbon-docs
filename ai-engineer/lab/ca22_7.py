# Purpose: what does a run cost, and what does the customer pay? Most are cheap, a few cost a hundred times as much. One price for all, a price by use, or a price per result: what's left over after a year, if customers reckon too?
import random
def runs(kind, n, r): m, s = {"light": (1.0, .8), "normal": (1.8, .9), "heavy": (3.3, 1.0)}[kind]; return [r.lognormvariate(m, s) for _ in range(n)]          # ₹ per run
def year(plan, seed=0):
    r = random.Random(seed); C = [(k := r.choices(["light", "normal", "heavy"], [.5, .4, .1])[0], int(r.paretovariate(1.3) * 60)) for _ in range(1500)]; out = []
    for month in range(12):
        inn = cost = 0.; stay = []
        for k, n in C:
            n = min(n, 6000); c = sum(runs(k, min(n, 60), r)) * n / min(n, 60); fair = c * 1.7          # what it would cost him elsewhere, by use
            p = {"one price per run, ₹14": 14 * n, "by use, cost + 40%": c * 1.4, "only for results, ₹20": 20 * n * .72, "₹1,500 + use, + 25%": 1500 + c * 1.25}[plan]; inn += p; cost += c
            if p < fair * 1.15 or r.random() < .85: stay.append((k, n))          # whoever pays clearly too much looks around
        C = stay + [(r.choices(["light", "normal", "heavy"], [.5, .4, .1] if "use" in plan else [.35, .4, .25])[0], int(r.paretovariate(1.3) * 60)) for _ in range(75)]; out.append((inn, cost, len(C)))          # a fixed price attracts the heavy ones
    return out
if __name__ == "__main__":
    r = random.Random(0); L = sorted(runs("light", 5000, r) + runs("normal", 4000, r) + runs("heavy", 1000, r)); print(f"10,000 runs: the middle one costs ₹{L[5000]:.1f}, the dearest per cent over ₹{L[9900]:.0f}; the dearest 5% make up {sum(L[9500:]) / sum(L):.0%} of all costs\n\nplan                      | month 1: left over | month 12: left over | customers after a year")
    for p in ("one price per run, ₹14", "by use, cost + 40%", "only for results, ₹20", "₹1,500 + use, + 25%"): Y = year(p); a, b = Y[0], Y[-1]; print(f"{p:26}| {(a[0] - a[1]) / a[0]:18.0%} | {(b[0] - b[1]) / b[0]:19.0%} | {b[2]:,}")
