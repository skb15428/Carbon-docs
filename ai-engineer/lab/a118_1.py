# Purpose: “60 requests per minute” is the usual limit. What does it say about language models? Two customers who both keep to it. And three ways of counting a minute: which one really keeps the limit?
import numpy as np
from collections import deque
LIMIT = 100_000          # tokens per minute
class Window:          # a new count begins with each full minute
    def __init__(s): s.m, s.u = -1, 0
    def ok(s, t, n): s.m, s.u = (int(t // 60), 0) if int(t // 60) != s.m else (s.m, s.u); f = s.u + n <= LIMIT; s.u += n * f; return f
class Sliding:          # the last 60 seconds, counted exactly
    def __init__(s): s.q, s.u = deque(), 0
    def ok(s, t, n):
        while s.q and s.q[0][0] <= t - 60: s.u -= s.q.popleft()[1]
        f = s.u + n <= LIMIT; f and s.q.append((t, n)); s.u += n * f; return f
class Bucket:          # fills up evenly, 1,667 tokens a second; holds at most `room`
    def __init__(s, room=20_000): s.room = s.b = room; s.t = 0.
    def ok(s, t, n): s.b = min(s.room, s.b + (t - s.t) * LIMIT / 60); s.t = t; f = n <= s.b; s.b -= n * f; return f
def worst(L, T, N): ok = [(t, n) for t, n in zip(T, N) if L.ok(t, n)]; t, n = np.array([x[0] for x in ok]), np.array([x[1] for x in ok]); return max(n[(t >= a) & (t < a + 60)].sum() for a in t), max(n[(t >= a) & (t < a + 1)].sum() for a in t), n.sum() / (LIMIT * (T[-1] - T[0]) / 60)
if __name__ == "__main__":
    print("both send 50 requests in a minute, limit 60\n         | tokens per request | tokens in the minute | cost at ₹80 / ₹400"); [print(f"{n} | {i:7,} + {o:5,} | {50 * (i + o):20,} | ₹{50 * (i * 80 + o * 400) / 1e6:.2f}") for n, i, o in (("Asha    ", 300, 150), ("Ravi    ", 30000, 1500))]
    r = np.random.default_rng(0); T = np.sort(np.concatenate([r.uniform(0, 600, 900), *[r.uniform(60 * k - 3, 60 * k + 3, 90) for k in range(1, 10)]])); N = r.integers(500, 3000, len(T))          # a program that sends a lot just around each full minute
    print("\nlimit 100,000 tokens a minute, a customer who always wants more, mostly around the full minute\nhow it's counted            | most in any 60 s | most in 1 second | of the limit used"); [print(f"{n:27} | {a:16,.0f} | {b:16,.0f} | {c:.0%}") for n, L in (("each full minute", Window()), ("the last 60 seconds", Sliding()), ("bucket that fills evenly", Bucket())) for a, b, c in [worst(L, T, N)]]
