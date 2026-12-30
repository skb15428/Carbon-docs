# Purpose: “May I send this offer?” The agent waits for a person, and he's having lunch. Leave the room switched on meanwhile, or put it to sleep at once? Sleeping costs nothing, but going to sleep and waking up do. 100,000 questions; after how many minutes should the light go off?
import random
def bill(after, n=100_000, room=1.1 / 60, sleep=.12, seed=0):          # room: ₹ a minute switched on; sleep: ₹ for storing the state and waking up; after: minutes until it's put to sleep (None: never)
    r = random.Random(seed); cost = slow = best = 0.
    for _ in range(n):
        w = r.lognormvariate(1.6, 2.1); w = min(w, 14 * 1440); cost += w * room if after is None or w <= after else after * room + sleep; slow += after is not None and w > after; best += min(w * room, sleep)          # middle about 5 minutes, but some come back after days
    return cost, slow / n, best
def moved(hours, seed=1, n=50_000): r = random.Random(seed); return sum(r.expovariate(1 / 60) < hours for _ in range(n)) / n          # price, stock or order have changed since the question was asked (on average every 60 hours)
if __name__ == "__main__":
    print("100,000 questions to people\n\nlight off after | ₹ a month | woken up again (0.7 s)"); [print(f"{('never' if a is None else 'at once' if a == 0 else f'{a:.0f} minutes'):15} | {c:9,.0f} | {s:.0%}") for a in (None, 0, 2, .12 / (1.1 / 60), 15, 60) for c, s, _ in [bill(a)]]; print(f"if you knew beforehand how long it takes: ₹{bill(0)[2]:,.0f}")
    print("\nwhen the answer comes the world may have moved on:"); [print(f"   after {h:3} hours in {moved(h):4.0%} of the cases → check once more before acting") for h in (1, 24, 72)]
