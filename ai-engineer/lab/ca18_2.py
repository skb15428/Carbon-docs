# Purpose: the team may use 1,000,000 tokens a minute. But the gateway runs as twelve copies, and each sees only its own traffic. Who counts? Each for itself, everybody at one central counter, or each fetches a parcel from the central one and works from that. And what if the central one is gone for a moment?
import random
def minute(way, copies=12, limit=1_000_000, want=1.6, parcel=20_000, seed=0, trip=.0012, down=(.5, .6)):          # want: how much more than allowed is asked for; central counter gone from second 30 to 36
    r = random.Random(seed); central = 0; mine = [0] * copies; have = [0] * copies; used = asked = trips = there = served = 0; t = 0.; w = [r.choice([1, 1, 1, 4]) for _ in range(copies)]; lost = 0
    n = int(limit * want / 1500); T = sorted(r.random() for _ in range(n))
    for t in T:
        c = r.choices(range(copies), w)[0]; k = int(min(8000, max(100, r.lognormvariate(7, .7)))); asked += k; gone = down[0] < t < down[1]
        if way == "alone, full limit": ok = mine[c] + k <= limit
        elif way == "alone, a twelfth": ok = mine[c] + k <= limit / copies
        elif way == "ask every time":
            trips += 1; ok = (not gone) and central + k <= limit
            if ok: central += k
        else:
            while have[c] < k and not gone and central < limit: p = min(max(parcel, k), limit - central); central += p; have[c] += p; trips += 1
            ok = have[c] >= k
            if ok: have[c] -= k
        if ok: mine[c] += k; used += k
        there += gone; served += gone and ok
    return used / limit, served / there, trips, trips * trip / n * 1000
if __name__ == "__main__":
    print("limit 1,000,000 tokens a minute, 1.6 times as much is asked for; the central counter is gone for 6 seconds\n\nway                          | used of the limit | answered in the 6 seconds without it | questions to the central one | extra time each"); 
    for n, k, kw in (("each for itself, full limit", "alone, full limit", {}), ("each for itself, a twelfth", "alone, a twelfth", {}), ("ask the central one each time", "ask every time", {}), ("fetch parcels of 5,000", "parcels", dict(parcel=5000)), ("fetch parcels of 20,000", "parcels", {}), ("fetch parcels of 80,000", "parcels", dict(parcel=80_000))): R = [minute(k, seed=s, **kw) for s in range(20)]; a, b, c, d = (sum(x) / 20 for x in zip(*R)); print(f"{n:29}| {a:17.0%} | {b:35.0%} | {c:28,.0f} | {d:.2f} ms")
