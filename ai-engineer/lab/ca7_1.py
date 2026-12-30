# Purpose: who's to blame when a turn takes too long? Seven stages with typical values and their spread, 100,000 turns. The averages add up nicely, but customers remember the slow ones. Which stage makes those, and what does it bring to ask twice?
import numpy as np
R = np.random.default_rng(0); N = 100_000
STAGES = {"line there": (45, .25), "end of speech": (420, .30), "listen: last words": (90, .35), "model: first sentence": (330, .55), "speak: first sound": (110, .35), "line back": (45, .25), "buffer against wobble": (60, .10)}          # median in ms, spread (log)
def draw(m, s, n=N): x = m * np.exp(R.normal(0, s, n)); slow = R.random(n) < .02; return np.where(slow, x * 3, x)          # 2% of all calls hang at some stage
def table(T):
    t = sum(T.values()); q = lambda x, p: np.percentile(x, p); worst = t > q(t, 95); print(f"{'stage':22} | median |  p95  | share of the time | in the slowest 5%")
    for n, x in T.items(): print(f"{n:22} | {q(x, 50):6.0f} | {q(x, 95):5.0f} | {x.mean() / t.mean():16.0%}  | {x[worst].mean() / t[worst].mean():.0%}")
    print(f"{'together':22} | {q(t, 50):6.0f} | {q(t, 95):5.0f} |   (adding up the p95s would give {sum(q(x, 95) for x in T.values()):,.0f}: far too gloomy)\n"); return t
if __name__ == "__main__":
    T = {n: draw(*v) for n, v in STAGES.items()}; t = table(T); q = lambda x: f"median {np.percentile(x, 50):5.0f} ms, p95 {np.percentile(x, 95):5.0f}, under a second {np.mean(x < 1000):.0%}"; print("as it is:                                        ", q(t))
    m, s = STAGES["model: first sentence"]; second = draw(m, s) + 450; hedge = np.minimum(T["model: first sentence"], second); a = t - T["model: first sentence"] + hedge; print("model silent for 450 ms? ask a second one as well:", q(a), f"({np.mean(T['model: first sentence'] > 450):.0%} asked twice)")
    e = np.minimum(T["end of speech"], 200 * np.exp(R.normal(0, .3, N))); b = a - T["end of speech"] + e; print("+ judge the end of speech by the text too:       ", q(b)); c = b - T["line there"] - T["line back"] + 2 * draw(15, .25); print("+ server in the same country:                    ", q(c))
