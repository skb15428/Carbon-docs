# Purpose: New Year's Eve, 40% more than fits. Five ways of dealing with it, measured by what counts: how many people get a first word within 5 seconds, and how much does the card work for people who've already gone?
import random
from collections import deque
def run(way, seconds=600, places=100, hold=10., over=1.4, patience=20):
    r = random.Random(5); q, busy, t, ok, late, gone, no, waste, n = deque(), [], 0., 0, 0, 0, 0, 0., 0; nxt = 0.
    while t < seconds:
        t += .05; busy = [b for b in busy if b > t]
        while nxt <= t:
            n += 1; nxt += r.expovariate(places / hold * over); full = len(q)
            if way == "say no from 40 on" and full >= 40: no += 1
            else: q.append(nxt)
        while q and len(busy) < places:
            a = q.pop() if way == "newest first" else q.popleft(); w = t - a; h = r.expovariate(1 / hold)
            if way in ("smaller model for free ones", "that + say no from 40 on") and len(q) > 10: h *= .55          # shorter answers, quicker model
            if w > patience:
                gone += 1
                if way != "everybody into the queue": continue          # look first whether he's still there
                waste += h
            elif w <= 5: ok += 1
            else: late += 1
            busy.append(t + h)
        if way == "that + say no from 40 on":
            while len(q) > 40: q.pop(); no += 1
    return ok / n, late / n, (gone + len(q)) / n, no / n, waste / (seconds * places)
if __name__ == "__main__":
    print("140% load for 10 minutes       | word ≤ 5 s | later | gave up | “please later” | cards busy for nobody")
    for w in ("everybody into the queue", "newest first", "say no from 40 on", "smaller model for free ones", "that + say no from 40 on"): a = run(w); print(f"{w:30} | {a[0]:10.0%} | {a[1]:5.0%} | {a[2]:7.0%} | {a[3]:14.0%} | {a[4]:.0%}")
