# Purpose: the second question of a chat contains the whole first one again. If it lands on the card that still has its notes, that costs nearly nothing. 60 servers, 6,000 chats: who sends where, what's the share of notes found again, and does one server get too much?
import random, hashlib
from collections import OrderedDict
def run(rule, servers=60, chats=6000, asks=40_000, room=140, limit=1.25):
    r = random.Random(0); cache = [OrderedDict() for _ in range(servers)]; load = [0.] * servers; peak = []; hit = tot = 0; turn = {}; done = 0
    for t in range(asks):
        c = min(int(r.paretovariate(1.1)) - 1, chats - 1) if r.random() < .15 else r.randrange(chats); k = turn[c] = turn.get(c, 0) + 1; size = 1500 + 500 * min(k, 12)          # rules, tools and the chat so far
        h = lambda j: int(hashlib.md5(f"{c}-{j}".encode()).hexdigest(), 16) % servers; load = [x * .985 for x in load] if t % 20 == 0 else load; avg = sum(load) / servers
        s = r.randrange(servers) if rule == "anywhere" else h(0) if rule == "always the same server" else next((h(j) for j in range(4) if load[h(j)] <= avg * limit + 3), min(range(servers), key=load.__getitem__))
        known = cache[s].pop(c, 0); hit += known; tot += size; cache[s][c] = size; load[s] += (size - known) / 1000 + 1.2
        if len(cache[s]) > room: cache[s].popitem(last=False)
        if t > asks / 2 and t % 500 == 0: peak.append(max(load) / (sum(load) / servers))
    return hit / tot, sum(peak) / len(peak)
if __name__ == "__main__":
    print("the next question goes …            | read again from notes | fullest server against the average")
    for n in ("anywhere", "always the same server", "the same, unless it's too full"): h, p = run(n); print(f"{n:35} | {h:21.0%} | {p:.2f} ×")
    print("\nplus: rules and tools at the front are the same for everybody → every server has them after the first second")
