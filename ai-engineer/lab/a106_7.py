# Purpose: the exercise: the heart of a serving engine. In each round: who may come in, who reads how much, who writes a token? With a limit for reading per round, a limit for notes in memory, getting out again when it's too tight, and customers who hang up.
from collections import deque
class Engine:
    def __init__(s, budget=512, room=4000, seats=64): s.budget, s.room, s.seats, s.wait, s.run, s.log, s.t = budget, room, seats, deque(), [], [], 0
    def add(s, id, prompt, out): assert prompt + out <= s.room, "can never fit"; s.wait.append(dict(id=id, prompt=prompt, out=out, read=0, done=0, kicked=0))
    def held(s): return sum(r["read"] + r["done"] - r.get("again", 0) for r in s.run)
    def abort(s, id): s.run = [r for r in s.run if r["id"] != id]; s.wait = deque(r for r in s.wait if r["id"] != id)          # hung up: the place is free at once
    def step(s):
        s.t += 1; out, budget = [], s.budget; writers = [r for r in s.run if r["read"] == r["prompt"] + r.get("again", 0)]
        while s.held() + len(writers) > s.room: v = s.run.pop(); v["kicked"] += 1; v["again"] = v["done"]; v["read"] = 0; s.wait.appendleft(v); writers = [r for r in writers if r is not v]          # too tight: the youngest gets out, is read again later
        for r in writers: r["done"] += 1; budget -= 1; out.append((r["id"], r["done"]))          # everybody who has finished reading gets one token: writing first, that keeps the pace
        for r in s.run:          # what's left of the budget goes into reading
            if r in writers or budget <= 0: continue
            need = r["prompt"] + r.get("again", 0) - r["read"]; k = min(need, budget, s.room - s.held()); r["read"] += k; budget -= k
        while s.wait and len(s.run) < s.seats and budget > 0 and s.held() + s.wait[0]["prompt"] + s.wait[0]["done"] < s.room * .95: r = s.wait.popleft(); k = min(r["prompt"] + r.get("again", 0), budget); r["read"] = k; budget -= k; s.run.append(r)
        s.log.append(s.held()); fin = [r for r in s.run if r["done"] >= r["out"]]; s.run = [r for r in s.run if r["done"] < r["out"]]; return out, [r["id"] for r in fin]
def drive(e, limit=5000):
    got, end = {}, {}
    while (e.run or e.wait) and e.t < limit: o, f = e.step(); [got.setdefault(i, []).append((n, e.t)) for i, n in o]; end.update({i: e.t for i in f})
    return got, end
if __name__ == "__main__":
    e = Engine(); e.add("a", 100, 50); e.add("b", 100, 5); e.add("c", 100, 20); g, end = drive(e); assert end["b"] < end["c"] < end["a"]; print("three people, answers of 50, 5 and 20 tokens: done in round", end)
    e = Engine(); e.add("a", 100, 60); [e.step() for _ in range(5)]; e.add("long", 3000, 5); g, end = drive(e); T = [t for _, t in g["a"]]; assert max(b - a for a, b in zip(T, T[1:])) == 1; print(f"a long question of 3,000 tokens comes in: “a” gets a token in every round all the same; the long one is done in round {end['long']}")
    e = Engine(room=2000); [e.add(i, 300, 300) for i in range(8)]; g, end = drive(e); assert len(end) == 8 and max(e.log) <= 2000 and all([n for n, _ in v] == list(range(1, 301)) for v in g.values()); print(f"8 people, room for 2,000 tokens: never more than {max(e.log):,} used, everybody gets all 300 tokens in the right order, all done in round {max(end.values())}")
    e = Engine(); e.add("x", 100, 1000); [e.step() for _ in range(10)]; e.abort("x"); assert e.held() == 0; print("hung up: place free at once")
