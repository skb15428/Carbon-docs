# Purpose: the provider changes the model behind the same name overnight. How quickly do you notice? 1,000 questions per hour; four signals, and how many hours until they're sure (at most one false alarm a month).
import numpy as np
from scipy.stats import norm
def hours(before, after, n, sd=None, false=1 / 720, sure=.9):          # n: observations per hour; share (sd None) or mean value with spread sd; two-sided test on sums, power 90%
    z = norm.isf(false / 2) + norm.isf(1 - sure); s = sd if sd else np.sqrt(before * (1 - before)); return (z * s / (after - before)) ** 2 / n
if __name__ == "__main__":
    print("signal                                             | before → after | known after"); f = lambda h: f"{h * 60:.0f} minutes" if h < 1 else f"{h:.0f} hours" if h < 48 else f"{h / 24:.0f} days"
    for n, a, b, k, sd in (("thumbs down (2% of the people press anything)", .10, .14, 20, None), ("60 test questions once a day", 44 / 60, 37 / 60, 2.5, None), ("60 test questions every hour", 44 / 60, 37 / 60, 60, None), ("a judge model looks at 5% of the answers", .82, .77, 50, None), ("length of the answers (tokens)", 220, 262, 1000, 130), ("form not kept (JSON, language, refusals)", .01, .035, 1000, None)): print(f"{n:50} | {a if sd else round(a * 100, 1):5}{'' if sd else '%'} → {b if sd else round(b * 100, 1)}{'' if sd else '%'} | {f(hours(a, b, k, sd))}")
