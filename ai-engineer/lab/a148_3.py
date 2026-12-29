# Purpose: since yesterday the answers are worse. In between lie 64 changes: code, prompts, index, model, rules. Trying them all takes a day. Halving takes six steps, if the exam doesn't lie. And what if it does now and then?
import math, numpy as np
def good(i, culprit, n, r, before=.91, after=.84): return r.binomial(n, before if i < culprit else after) / n          # exam with n cases on the state after change i
def halve(N, culprit, n, r):
    lo, hi, tests = 0, N, 0          # state lo is good, state hi is bad
    while hi - lo > 1: m = (lo + hi) // 2; tests += 1; lo, hi = (m, hi) if good(m, culprit, n, r) > .875 else (lo, m)
    return hi, tests
def bayes(N, culprit, n, r, sure=.95):          # keeps a probability for every change and tests where it halves
    p = np.full(N + 1, 1 / N); p[0] = 0; tests = 0
    while p.max() < sure and tests < 60:
        c = np.cumsum(p); m = int(np.abs(c[1:N] - .5).argmin()) + 1; k = round(good(m, culprit, n, r) * n); tests += 1; ll = lambda q: k * math.log(q) + (n - k) * math.log(1 - q); a, b = ll(.91), ll(.84); w = np.where(np.arange(N + 1) > m, math.exp(a - max(a, b)), math.exp(b - max(a, b))); p = p * w; p /= p.sum()
    return int(p.argmax()), tests
if __name__ == "__main__":
    print("64 changes, exam falls from 91 to 84%\nmethod                       | cases per exam | finds the right one | exams | cases altogether")
    for name, f, n in (("halve", halve, 100), ("halve", halve, 600), ("halve with probabilities", bayes, 100)):
        R = []; [R.append((lambda c, r: (f(64, c, n, r), c))(int(np.random.default_rng(s).integers(1, 65)), np.random.default_rng(s + 1000))) for s in range(500)]; ok = np.mean([x[0] == c for x, c in R]); t = np.mean([x[1] for x, _ in R]); print(f"{name:28} | {n:14} | {ok:19.0%} | {t:5.1f} | {t * n:,.0f}")
    print("\nbefore that, for free: which change went live just before the curve bent? In four out of five cases it's that one. Undo first, understand afterwards")
