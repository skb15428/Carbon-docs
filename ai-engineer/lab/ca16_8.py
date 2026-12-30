# Purpose: solution to the exercise: a waiting room for pictures. Those of the same format paint together, nobody waits longer than allowed, and nobody can push past the others with 500 orders.
from collections import Counter
class Room:
    def __init__(s, together=4, patience=2.): s.together, s.patience, s.Q, s.had = together, patience, [], Counter()          # Q: (when it came, person, order number, format)
    def add(s, person, number, form, now):
        if all(q[2] != number for q in s.Q): s.Q.append((now, person, number, form))          # the same number twice: only once
    def next(s, now):          # what should the card that's just become free paint? [] = better wait a moment
        if not s.Q: return []
        turn = lambda q, extra=Counter(): (s.had[q[1]] + extra[q[1]], q[0]); first = min(s.Q, key=turn); late = now - min(q[0] for q in s.Q) >= s.patience; best = []
        for f in {q[3] for q in s.Q}:
            G, B, extra = [q for q in s.Q if q[3] == f], [], Counter()
            while G and len(B) < s.together: q = min(G, key=lambda q: turn(q, extra)); G.remove(q); B.append(q); extra[q[1]] += 1          # whoever's had least gets on first
            if len(B) == s.together or (late and f == first[3]): best.append((first not in B, -len(B), B[0][0], B))
        if not best: return []
        B = min(best, key=lambda b: b[:3])[3]
        for q in B: s.Q.remove(q); s.had[q[1]] += 1
        return [q[2] for q in B]
if __name__ == "__main__":
    r = Room()
    for i in range(6): r.add("shop", f"s{i}", "square", 0.)
    r.add("Asha", "a1", "square", .5); r.add("Ravi", "r1", "wide", .6); r.add("Asha", "a1", "square", .7)
    for t in (.8, .9, 2.1, 2.7, 2.8): print(f"{t:.1f} s: {r.next(t) or 'better wait a moment'}")
    q = Room(); [q.add("shop", f"s{i}", "square", 0.) for i in range(20)]; q.next(0.); q.add("Asha", "a", "square", 1.); assert q.next(1.)[0] == "a", "whoever has had least comes first"
    q = Room(); q.add("Meera", "m", "wide", 0.); assert q.next(1.) == [] and q.next(2.) == ["m"], "alone, but after two seconds it starts all the same"
    q = Room(); q.add("Leela", "l", "wide", 0.); q.add("Leela", "l", "wide", 1.); assert q.next(5.) == ["l"] and q.next(9.) == [], "sent twice, painted once"; print("everything right")
