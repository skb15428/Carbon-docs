# Purpose: solution to the exercise: daily monitoring in one function: quality with an honest margin, comparison with the last two weeks, and an alarm only if the drop is both certain and large enough to matter.
import math
def margin(good, n, z=1.96): p = good / n; d = 1 + z * z / n; m = (p + z * z / 2 / n) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d; return m - h, m + h          # Wilson
def look(today, before, matters=.03):          # today, before: (good, judged)
    p, q = today[0] / today[1], before[0] / before[1]; s = math.sqrt(p * (1 - p) / today[1] + q * (1 - q) / before[1]); lo, hi = (q - p) - 1.96 * s, (q - p) + 1.96 * s
    return "alarm: certainly worse, and by enough to matter" if lo > 0 and q - p >= matters else "look at it: worse, but not certain" if q - p >= matters else "quiet"
if __name__ == "__main__":
    for n, t, b in (("Monday", (275, 300), (3864, 4200)), ("Tuesday", (259, 300), (3864, 4200)), ("Wednesday, only 40 judged", (34, 40), (3864, 4200)), ("millions, −0.4 points", (916_000, 1_000_000), (12_880_000, 14_000_000))): a, c = margin(*t); print(f"{n:26} {t[0] / t[1]:.1%} ({a:.1%} to {c:.1%}), before {b[0] / b[1]:.1%} → {look(t, b)}")
    assert look((275, 300), (3864, 4200)) == "quiet" and look((259, 300), (3864, 4200)).startswith("alarm") and look((34, 40), (3864, 4200)).startswith("look") and look((916_000, 1_000_000), (12_880_000, 14_000_000)) == "quiet"
