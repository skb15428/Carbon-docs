# Purpose: the providers charge a tenth for the beginning of a question if it's the same as last time. Word for word. In sixty programs many begin with the time or the name of the customer, and then nothing's the same. The gateway sees all of them: how much is thrown away, and what can it do about it?
import hashlib, random
from collections import defaultdict
PRICE, CHEAP = 80 / 1e6, 8 / 1e6
def programs(n=60, seed=0):          # each has instructions, tools, perhaps documents, and something that changes; the bad ones put that first
    r = random.Random(seed); L = []
    for i in range(n): L.append(dict(name=f"p{i}", calls=int(r.paretovariate(1.1) * 400), fixed=r.randrange(800, 9000), tail=r.randrange(100, 900), habit=r.choices(["good", "time first", "name first", "tools shuffled"], [.5, .2, .15, .15])[0]))
    return L
def question(p, k, r):          # as blocks (text, tokens); the provider compares from the front, in steps of 128 tokens
    now, who, f = f"It's {k // 3}:{k % 60:02}", f"customer {r.randrange(5000)}", p["fixed"]
    tools = [(f"{p['name']} tool {i}", f // 20) for i in range(5)]; rules = [(f"{p['name']} rules {i}", f * 3 // 40) for i in range(10)]
    if p["habit"] == "tools shuffled": r.shuffle(tools)
    B = tools + rules + [(now, 10), (who, 10), (f"question {k} {r.random()}", p["tail"])]
    return [(now, 10)] + [b for b in B if b[0] != now] if p["habit"] == "time first" else [(who, 10)] + [b for b in B if b[0] != who] if p["habit"] == "name first" else B
def tidy(B): F = [b for b in B if "tool" in b[0] or "rules" in b[0]]; return sorted(F, key=lambda b: ("rules" in b[0], int(b[0].split()[-1]))) + [b for b in B if b not in F]          # what never changes goes to the front, always in the same order
def month(P, fix, seed=1):
    r = random.Random(seed); seen = defaultdict(set); bill = defaultdict(float); inp = hit = 0; per = {}
    for p in P:
        a = b = 0
        for k in range(200):          # 200 calls each stand for all of them
            B = question(p, k, r); B = tidy(B) if fix else B; h, same, size = hashlib.md5(), 0, 0
            for t, n in B:
                h.update(t.encode()); size += n; key = h.hexdigest()
                if key in seen[p["name"]] and same == size - n: same = size
                seen[p["name"]].add(key)
            same = same // 128 * 128 if same >= 1024 else 0; a += size; b += same
        w = p["calls"] * 30 / 200; inp += a * w; hit += b * w; per[p["name"]] = ((a - b) * PRICE + b * CHEAP) * w
    return inp, hit, per
if __name__ == "__main__":
    P = programs(); i, h, a = month(P, False); _, h2, b = month(P, True); print(f"60 programs, {sum(p['calls'] for p in P) * 30:,} calls a month, {i / 1e9:.1f} billion tokens to be read\n\n                    | read from the cache | bill for reading, a month\nas they come        | {h / i:19.0%} | ₹{sum(a.values()):,.0f}\nput in order        | {h2 / i:19.0%} | ₹{sum(b.values()):,.0f}")
    print("\nby habit:"); [print(f"   {k:15} {sum(p['habit'] == k for p in P):3} programs | saves ₹{sum(a[p['name']] - b[p['name']] for p in P if p['habit'] == k):9,.0f} a month") for k in ("good", "time first", "name first", "tools shuffled")]
    T = sorted(P, key=lambda p: b[p["name"]] - a[p["name"]])[:3]; print("\nletter to three teams:"); [print(f"   {p['name']}: “{p['habit']}” costs you ₹{a[p['name']] - b[p['name']]:,.0f} a month. Move it to the end.") for p in T]
