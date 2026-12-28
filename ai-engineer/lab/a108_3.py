# Purpose: the order in the prompt decides. Five ways to build the same prompt for 1,000 requests of a shop assistant (200 customers, 150 different passages); counted is how much of it is the same as in an earlier request, from the very front. And what the small mistakes cost: a clock, a name, an unsorted JSON.
import json, random
from a108_2 import Blocks
r = random.Random(0); W = lambda n, s: [f"{s}{i}" for i in range(n)]          # n words of a fixed text
RULES, TOOLS, SHOTS = W(800, "r"), {f"tool{i}": W(60, f"t{i}_") for i in range(10)}, W(400, "s")
def tools(shuffle): k = list(TOOLS); shuffle and r.shuffle(k); return [w for t in k for w in [t] + TOOLS[t]]
def req(i): u = r.randrange(200); return dict(clock=[f"12:{i // 60 % 60:02}:{i % 60:02}"], day=["28 Dec"], name=[f"user{u}"], profile=W(80, f"u{u}_"), docs=W(600, f"d{r.randrange(150)}_"), q=W(30, f"q{i}_"))
WAYS = {
    "clock right at the front": lambda x: x["clock"] + RULES + tools(0) + SHOTS + x["profile"] + x["docs"] + x["q"],
    "customer’s name in the first sentence": lambda x: x["name"] + RULES + tools(0) + SHOTS + x["profile"] + x["docs"] + x["q"],
    "tools in random order": lambda x: RULES + tools(1) + SHOTS + x["profile"] + x["docs"] + x["q"],
    "fixed, customer, passages, question": lambda x: RULES + tools(0) + SHOTS + x["day"] + x["profile"] + x["docs"] + x["clock"] + x["q"],
    "fixed, passages, customer, question": lambda x: RULES + tools(0) + SHOTS + x["day"] + x["docs"] + x["profile"] + x["clock"] + x["q"]}
if __name__ == "__main__":
    print(f"{'order':38} | from the cache | ₹ per 1,000 requests (₹80 fresh, ₹8 cached per million)")
    for n, f in WAYS.items():
        r.seed(1); B = Blocks(10 ** 9); hit = tot = 0
        for i in range(1000): p = [hash(w) for w in f(req(i))]; hit += B.add(p); tot += len(p)
        print(f"{n:38} | {hit / tot:14.0%} | {((tot - hit) * 80 + hit * 8) / 1e6:.0f}")
    a, b = {"name": "kettle", "price": 1499}, {"price": 1499, "name": "kettle"}; print(f"\nthe same content, different text: {json.dumps(a)} | {json.dumps(b)}\nwith sort_keys=True both: {json.dumps(a, sort_keys=True)}, equal: {json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)}")
