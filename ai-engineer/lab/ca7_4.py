# Purpose: “Where's my order?” costs 0.4 to 4 seconds in the old warehouse system. Silence on the telephone for more than 1.5 seconds sounds like “hung up”. Four ways compared: how often is it embarrassingly silent, and how long until the answer?
import numpy as np
R = np.random.default_rng(2); N = 50_000; TOOL = np.clip(900 * np.exp(R.normal(0, .7, N)), 150, 12_000); THINK = 330 * np.exp(R.normal(0, .4, N)); SAY = 1600          # ms; a filler sentence lasts 1.6 s
def way(name):
    if name == "silent until it's there": quiet = THINK + TOOL + THINK; return quiet, quiet
    if name == "“one moment, I'm looking”": quiet = np.maximum(TOOL + THINK - SAY, 0); return np.maximum(quiet, THINK), THINK + np.maximum(SAY, TOOL + THINK)          # looks while it speaks
    known = R.random(N) < .72          # the caller's number is known, and it's about the latest order
    ready = np.maximum(TOOL - 6000, 0); a, b = way("“one moment, I'm looking”"); quiet, total = np.where(known, ready + THINK, a), np.where(known, ready + THINK, b)          # fetched during the greeting, 6 s head start
    if name == "+ limit: 5 s, then “I'll text you”": late = np.where(known, ready, TOOL) > 5000; return np.where(late, np.minimum(quiet, 1500), quiet), np.where(late, 5000 + 400, total)
    return quiet, total
if __name__ == "__main__":
    print("way                                | silent for more than 1.5 s | until the answer: median, p95")
    for n in ("silent until it's there", "“one moment, I'm looking”", "+ fetched while greeting", "+ limit: 5 s, then “I'll text you”"): q, t = way(n); print(f"{n:34} | {np.mean(q > 1500):26.0%} | {np.median(t) / 1000:.1f} s, {np.percentile(t, 95) / 1000:.1f} s")
    print("\nreading may start early, writing never: “cancel the order” only after a clear yes, and with a key so that it doesn't happen twice")
