# Purpose: when do you stop? Week by week the score gets better, but by less and less. A curve through the points says where it ends, and a sum says from when the next week costs more than it brings.
import numpy as np
from scipy.optimize import curve_fit
WEEK, SCORE = np.arange(1, 9), np.array([.720, .752, .774, .790, .799, .806, .809, .812])
f = lambda w, end, gap, k: end - gap * np.exp(-k * w)
def look(n, week_cost=75_000, per_point=12_000, months=12):          # ₹ a week; ₹ a month per percentage point
    (end, gap, k), _ = curve_fit(f, WEEK[:n], SCORE[:n], p0=(.85, .15, .4), maxfev=20_000); nxt = (f(n + 1, end, gap, k) - f(n, end, gap, k)) * 100; return end, nxt, nxt * per_point * months, week_cost
if __name__ == "__main__":
    print("after week | score | the curve ends at | next week brings   | worth (12 months) | costs   | go on?")
    for n in (4, 5, 6, 7, 8): e, x, v, c = look(n); print(f"{n:10} | {SCORE[n - 1]:.1%} | {e:17.1%} | {x:+.2f} points{'':7} | ₹{v:15,.0f} | ₹{c:,} | {'yes' if v > c else 'NO'}")
    print("\ngoal 85%: from week 5 on it's plain that this way ends at 82. Not “we need four more weeks” but “we need another way”")
