# Purpose: is the repair real, or luck, and did it break something? Compares each version with today's, question by question: won, lost, how easily chance alone would do that (sign test); and splits the failures into "I don't know" and wrong claims.
from math import comb
import numpy as np
from a72_2 import base, better, known, prompt2, right, answer, search
from shop import refused
def sign_test(won, lost): n = won + lost; k = min(won, lost); return min(1, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1    # as if you tossed a coin for each question that changed
def look(f): a = [f(x) for x in known]; ok = np.array([right(t, x[1]) for t, x in zip(a, known)]); no = np.array([refused(t) for t in a]) & ~ok; return a, ok, no
_, old, no = look(base); print(f"{'':22} right | won lost | chance does that in | “I don’t know” | wrong claims\n{'today':22} {old.sum():5} |          |                     | {no.sum():14} | {(~old & ~no).sum():12}")
for name, f in (("reranker", lambda x: answer(x[0], better(x[0], 4))), ("2 passages", lambda x: answer(x[0], search(x[0], 2))), ("prompt", lambda x: prompt2(x[0], search(x[0]))), ("prompt + 2 passages", lambda x: prompt2(x[0], search(x[0], 2)))):
    a, new, no = look(f); won, lost = int((new & ~old).sum()), int((old & ~new).sum()); print(f"{name:22} {new.sum():5} | {won:3} {lost:4} | {sign_test(won, lost):19.0%} | {no.sum():14} | {(~new & ~no).sum():12}")
print("\nnew wrong claims of the last version, where “I don’t know” stood before:"); b = look(base)[2]; [print(f"  {x[0][:46]:46} → {t[:70]}") for x, t, was, ok, n in zip(known, a, b, new, no) if was and not ok and not n]
rng = np.random.default_rng(0); print("\nhow many questions until a real improvement is proven (in 80% of tries, below 5%)?")
for up, down in ((.20, .07), (.10, .05), (.05, .02)):
    for n in (50, 100, 200, 400, 800, 1600, 3200):
        w, l = rng.binomial(n, up, 400), rng.binomial(n, down, 400)
        if np.mean([a > b and sign_test(int(a), int(b)) < .05 for a, b in zip(w, l)]) >= .8: print(f"  {up:.0%} get better, {down:.0%} get worse (+{up - down:.0%}): about {n} questions"); break
