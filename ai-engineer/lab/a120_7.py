# Purpose: solution to the exercise: a router you can trust. By the question first, a check afterwards, a limit for the money, a small share for learning, and for each question it's written down why it went where.
import random
from collections import Counter
class Router:
    def __init__(s, small, large, score, check, limit=.6, learn=.05, money=1e9, seed=0): s.small, s.large, s.score, s.check, s.limit, s.learn, s.money, s.spent, s.log, s.r = small, large, score, check, limit, learn, money, 0., [], random.Random(seed)
    def pay(s, f, q): a, c = f(q); s.spent += c; return a
    def ask(s, q, must=False):          # must: never the small one (contracts, health, refunds)
        p = s.score(q); why = "must be the large one" if must else "looks hard" if p < s.limit else None; empty = s.spent >= s.money
        if why and not (empty and not must): a = s.pay(s.large, q); s.log.append(dict(q=q, p=p, way="large", why=why)); return a
        a = s.pay(s.small, q); good = s.check(q, a)
        if not good and not empty: b = s.pay(s.large, q); s.log.append(dict(q=q, p=p, way="small, then large", why="check failed", same=a == b)); return b
        if s.r.random() < s.learn and not empty: b = s.pay(s.large, q); s.log.append(dict(q=q, p=p, way="small", why="compared", same=a == b)); return a          # the person gets the small one's answer, we learn from the comparison
        s.log.append(dict(q=q, p=p, way="small", why="money used up" if empty and (why or not good) else "easy")); return a
    def report(s): P = [e["same"] for e in s.log if e["why"] == "compared"]; return dict(ways=dict(Counter(e["way"] for e in s.log)), agree=round(sum(P) / len(P), 2) if P else None, pairs=len(P), cost=round(s.spent, 2))
if __name__ == "__main__":
    r = random.Random(1); hard = lambda q: int(q.split("+").__len__()) > 3
    def small(q): return (sum(map(int, q.split("+"))) + (r.random() < (.5 if hard(q) else .03))), .03
    def large(q): return sum(map(int, q.split("+"))), .32
    Q = ["+".join(str(r.randrange(10, 99)) for _ in range(r.choice([2, 2, 3, 5, 6]))) for _ in range(4000)]; right = lambda R, A: sum(a == sum(map(int, q.split("+"))) for q, a in zip(Q, A)) / len(Q); make = lambda **k: Router(small, large, lambda q: 1 / q.count("+"), lambda q, a: a % 10 == sum(int(x) % 10 for x in q.split("+")) % 10 or r.random() < .3, **k)          # the check: does the last digit fit? it misses three in ten
    R = make(limit=.4); A = [R.ask(q) for q in Q]; print("router:   ", f"{right(R, A):.1%} right", R.report()); L = make(limit=9); B = [L.ask(q) for q in Q]; print("all large:", f"{right(L, B):.1%} right", L.report()); assert R.spent < .55 * L.spent and right(R, A) > .98
    M = make(limit=.4, money=20); [M.ask(q) for q in Q]; assert M.spent < 20.5 + 4000 * .03; Z = make(limit=0); Z.ask("1+2", must=True); assert Z.log[0]["way"] == "large"; assert R.report()["agree"] > .9 and R.report()["pairs"] > 50, "learns on the side how good the small one is"; print("everything right")
