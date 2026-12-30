# Purpose: solution to the exercise: a forecast from your own past. No estimate of days, only: how many things did we finish per week in the last months, and how many are still open? Draw from it 20,000 times.
import numpy as np
def forecast(done_per_week, open_now, grows=0., n=20_000, seed=0):          # grows: new things that turn up per week, on average
    r = np.random.default_rng(seed); left = np.full(n, float(open_now)); w = np.zeros(n, int)
    for _ in range(200): on = left > 0; left += np.where(on, r.poisson(grows, n) - r.choice(done_per_week, n), 0); w += on
    return w, left <= 0
def by(p, *a, **k): w, ok = forecast(*a, **k); return int(np.quantile(np.where(ok, w, 10**6), p))
if __name__ == "__main__":
    past = [3, 1, 4, 0, 2, 5, 2, 1, 3, 2]; print("finished per week so far:", past, "→ on average", np.mean(past)); print("18 open. The simple sum says", round(18 / np.mean(past), 1), "weeks")
    for g in (0., .6): print(f"new ones per week {g}: 50% after {by(.5, past, 18, g)} weeks, 85% after {by(.85, past, 18, g)}")
    assert by(.5, [2], 10) == 5 and by(.85, past, 18) > by(.5, past, 18) and by(.85, past, 18, .6) > by(.85, past, 18)
