# Purpose: solution to the exercise: budgets on four levels (company, department, team, program), checked in one go, with parcels for each copy of the gateway. Nobody can spend more than any of the levels above him allows, and what isn't used goes back.
import threading
class Book:          # the central one: knows all the levels
    def __init__(s, limits): s.limit, s.used, s.lock = dict(limits), {k: 0 for k in limits}, threading.Lock()
    def above(s, name): P = name.split("/"); return ["/".join(P[:i + 1]) for i in range(len(P))]          # "firm/shop/chat" → firm, firm/shop, firm/shop/chat
    def fetch(s, name, n):          # a parcel, or a smaller one, or nothing; all levels at once or not at all
        with s.lock:
            L = [k for k in s.above(name) if k in s.limit]; n = min([n] + [s.limit[k] - s.used[k] for k in L])
            if n <= 0: return 0
            for k in L: s.used[k] += n
            return n
    def back(s, name, n):
        with s.lock:
            for k in s.above(name): s.used[k] = s.used.get(k, 0) - n
class Copy:          # one of the twelve copies of the gateway
    def __init__(s, book, parcel=100): s.book, s.parcel, s.have, s.lock = book, parcel, {}, threading.Lock()
    def take(s, name, n):
        with s.lock:
            h = s.have.get(name, 0)
            if h < n: h += s.book.fetch(name, max(s.parcel, n - h))
            s.have[name] = h - n if h >= n else h; return h >= n
    def close(s):
        with s.lock: [s.book.back(k, v) for k, v in s.have.items()]; s.have = {}
if __name__ == "__main__":
    b = Book({"firm": 10_000, "firm/shop": 6_000, "firm/shop/chat": 5_000, "firm/shop/mail": 5_000, "firm/lab": 9_000}); C = [Copy(b) for _ in range(12)]; got = {"firm/shop/chat": 0, "firm/shop/mail": 0, "firm/lab": 0}; L = threading.Lock()
    def work(c, name):
        for _ in range(100):
            if c.take(name, 10):
                with L: got[name] += 10
    T = [threading.Thread(target=work, args=(c, n)) for c in C for n in got]; [t.start() for t in T]; [t.join() for t in T]; [c.close() for c in C]; print("36,000 wanted, taken:", got, "| books:", b.used)
    assert sum(got.values()) == b.used["firm"] <= 10_000 and got["firm/shop/chat"] + got["firm/shop/mail"] <= 6_000 and max(got["firm/shop/chat"], got["firm/shop/mail"]) <= 5_000, "no level is exceeded, and the books are right"
    b = Book({"firm": 100, "firm/a": 100}); c = Copy(b, 60); assert c.take("firm/a", 10) and b.used["firm"] == 60; c.close(); assert b.used["firm"] == 10, "what isn't used goes back"; assert not Copy(b).take("firm/a", 95) and b.used["firm"] in (10, 100); print("everything right")
