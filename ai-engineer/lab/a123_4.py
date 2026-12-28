# Purpose: better a simple answer than an error message. A ladder with five rungs, tried from the top; what do 10,000 people get in an ordinary hour and in one where the provider's nearly down?
import numpy as np
RUNG = [("full answer of the main model", .82), ("stand-in model", .68), ("kept answer to the same question", .60), ("only the pages found, no model", .35), ("honest sentence + we'll call you back", .10)]          # value: how many of those who get it are helped by it
def hour(up, ladder, n=10000, seed=0):          # up: probability that each rung works at the moment
    r = np.random.default_rng(seed); k = np.full(n, -1); 
    for i in ladder: k = np.where((k < 0) & (r.random(n) < up[i]), i, k)
    got = np.array([(k == i).mean() for i in range(5)]); return got, (k < 0).mean(), sum(g * v for g, (_, v) in zip(got, RUNG))
if __name__ == "__main__":
    print("who gets what?                        | " + " | ".join(f"rung {i + 1}" for i in range(5)) + " | error | helped"); good, bad = [.995, .99, .25, .999, 1.], [.05, .60, .25, .999, 1.]
    for t, up, l in (("ordinary hour, no ladder", good, [0]), ("ordinary hour, ladder", good, range(5)), ("provider down, no ladder", bad, [0]), ("provider down, stand-in", bad, [0, 1]), ("provider down, whole ladder", bad, range(5))): g, e, v = hour(up, l); print(f"{t:37} | " + " | ".join(f"{x:6.1%}" for x in g) + f" | {e:5.1%} | {v:.0%}")
