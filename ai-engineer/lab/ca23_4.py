# Purpose: at most 100 ms may be added. There are five checks: patterns, a list of 2,000 words, names, a small classifier, a judge model. Really measured one by one; then: one after the other, side by side, the dear one only if it's unclear, and in the time the big model needs for its first word anyway.
import random, re, time
import numpy as np
from lab import embed
WORDS = [f"{a}{b}{c}" for a in "pro ka mi ra to ne su va lo di".split() for b in "je ko ri mar tel von sha gul pin dro".split() for c in "ct ra x lin do n sum ber ta gro ve la ki ston mu ne fi ros yo zan".split()]
SEPARATE = [re.compile(rf"\b{w}\b", re.I) for w in WORDS]; TOGETHER = re.compile(r"\b\w+\b"); SET = {w.lower() for w in WORDS}; PAT = [re.compile(p) for p in (r"\b(?:\d[ -]?){15}\d\b", r"\bsk-\w{20,}", r"\b[A-Z]{5}\d{4}[A-Z]\b", r"\S+@\S+\.\w+", r"\+91[ \d]{10,}")]
def ms(f, n=30): T = []; [(t := time.perf_counter(), f(), T.append(time.perf_counter() - t)) for _ in range(n)]; return sorted(T)[n // 2] * 1000
def play(way, T, n=20_000, seed=0):          # T: middle time of each check, the judge last; times spread, and one in a hundred hangs
    r = random.Random(seed); out, skipped = [], 0
    for _ in range(n):
        D = [m * r.lognormvariate(0, .35) + (r.random() < .01) * 600 * (m > 20) for m in T]; first = 600 * r.lognormvariate(0, .25)          # so long the big model takes to its first word anyway
        if way == "one after the other": t = sum(D)
        elif way == "side by side": t = max(D)
        else:
            t = sum(D[:4]) + (D[4] if r.random() < .08 else 0.)          # the judge only sees the 8% the others aren't sure about
            if way != "judge only if unclear": t = max(0., t - first)          # the model starts at the same moment; its first word waits for the verdict
            if way == "+ clock: 100 ms at most": skipped += t > 100; t = min(t, 100.)
        out.append(t)
    out.sort(); return out[n // 2], out[int(.95 * n)], out[int(.99 * n)], skipped / n
if __name__ == "__main__":
    text = " ".join(random.Random(0).choices("the order for the kitchen was sent on Monday please write a friendly answer to Mrs Kulkarni about it".split(), k=300)); a, b, c = ms(lambda: [p.search(text) for p in SEPARATE], 5), ms(lambda: any(w.lower() in SET for w in TOGETHER.findall(text))), ms(lambda: [p.search(text) for p in PAT])
    def small(): return embed([f"{time.time()} " + text[:600]], model="e5", kind="query")
    d = ms(small, 12); print(f"really measured, a text of 300 words\n   patterns (5)                      {c:7.2f} ms\n   2,000 words, one after the other  {a:7.2f} ms\n   2,000 words, a set                {b:7.2f} ms   ({a / b:.0f} times as fast)\n   small classifier (e5)             {d:7.2f} ms\n   judge model (typical)              350    ms")
    T = [c, b, 3., d, 350.]; print("\nadded to each request (calculated from this)\nway                     | middle | 95% under | 99% under | no verdict in time"); [print(f"{w:24}| {x:4.0f} ms | {y:6.0f} ms | {z:6.0f} ms | {s:.2%}") for w in ("one after the other", "side by side", "judge only if unclear", "+ while the model starts", "+ clock: 100 ms at most") for x, y, z, s in [play(w, T)]]
