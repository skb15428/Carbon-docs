# Purpose: looking at parts (by topic, language, customer group). First the trap: with many small parts one always looks bad, although all are equally good. Then the other trap: the average rises in every part and still falls overall.
import numpy as np
from math import comb
r = np.random.default_rng(0)
print("a system that's really 80% good everywhere; 300 questions, split into equal parts\nparts | questions each | lowest part looks like (average) | at least one part 'significantly bad' | … with Holm")
def low(k, n): return sum(comb(n, i) * .8 ** i * .2 ** (n - i) for i in range(k + 1))          # how easily does chance give k or fewer?
def holm(p, a=.05): p = np.sort(p, axis=1); m = p.shape[1]; return (p[:, 0] < a / m)          # the smallest p-value has to beat a / number of parts
for parts in (1, 3, 5, 10, 20, 30): n = 300 // parts; T = np.array([low(k, n) for k in range(n + 1)]); x = r.binomial(n, .8, (20000, parts)); p = T[x]; print(f"{parts:5} | {n:14} | {x.min(1).mean() / n:32.0%} | {(p < .05).any(1).mean():37.0%} | {holm(p).mean():9.0%}")
print("\nthe average misleads: version B is better in each part and worse overall\n" + f"{'':10} easy questions    | hard questions     | all")
A, B = ((800, 720), (200, 100)), ((300, 276), (700, 378)); [print(f"{n:10} " + " | ".join(f"{k:3} of {m:3} = {k / m:.0%}" for m, k in v) + f" | {sum(k for _, k in v) / sum(m for m, _ in v):.0%}") for n, v in (("A, May", A), ("B, June", B))]
mix = lambda v, w: sum(k / m * x for (m, k), x in zip(v, w)); print(f"with the same mix (half and half): A {mix(A, (.5, .5)):.0%}, B {mix(B, (.5, .5)):.0%} → in June simply more hard questions came in")
