# Purpose: a server is taken away (spot machine, update). Three ways to leave: switch off at once, finish what's running, or finish and hand over what takes longer. How many answers are broken off?
import numpy as np
def play(way, notice=120., servers=8, rate=24., hours=24, every=3., seed=0):          # a server goes every 3 hours; answers take 9 seconds on average, some thinking ones up to 10 minutes
    r = np.random.default_rng(seed); broken = again = came = 0; per = rate / servers
    for _ in range(int(hours / every)):
        n = r.poisson(per * 900); start = -r.uniform(0, 900, n); L = np.where(r.random(n) < .03, r.uniform(60, 600, n), r.lognormal(2., .7, n)); live = start + L > 0; left = (start + L)[live]
        if way == "off at once": broken += live.sum()
        elif way == "off at once, still gets questions for 10 s": broken += live.sum() + r.poisson(per * 10)
        elif way == "finish first": broken += (left > notice).sum()
        else: again += (left > notice).sum()
    return broken, again, rate * 3600 * hours
if __name__ == "__main__":
    print("24 hours, 8 servers, 24 questions per second, 8 times a server is taken away with 2 minutes' notice\nway                                          | broken off | goes on elsewhere")
    for w in ("off at once, still gets questions for 10 s", "off at once", "finish first", "finish first, hand over the rest"): a = [play(w, seed=i) for i in range(50)]; print(f"{w:44} | {np.mean([x[0] for x in a]):10.0f} | {np.mean([x[1] for x in a]):.0f}")
    print("\nhand over: another server gets the question plus the text written so far as a beginning, and writes on. The user notices a pause of a second")
