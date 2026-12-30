# Purpose: 10 credits left, two phones, the button pressed on both at the same moment. And: the card breaks down in the middle, the message comes twice, the server restarts. Who pays for what? Three ways of booking, with 20,000 orders and real threads.
import random, sqlite3, threading
def shop(way, n=20_000, seed=0, price=1):
    r = random.Random(seed); money = {u: 50 for u in range(500)}; got = {u: 0 for u in money}; held, paidfor = {}, 0; free = lost = 0
    for i in range(n):
        u = r.randrange(500); broken, twice, crash = r.random() < .02, r.random() < .01, r.random() < .005
        if way == "afterwards":          # paint first, then take the credits
            if money[u] < price: continue
            if broken: continue
            got[u] += 1
            if crash: free += 1; continue          # restarted between the picture and the booking
            money[u] -= price * (2 if twice else 1); lost += twice
        elif way == "before":          # take first, then paint
            if money[u] < price: continue
            money[u] -= price * (2 if twice else 1); lost += twice
            if broken or crash: lost += 1; continue
            got[u] += 1
        else:          # set aside with the order number; then book it or give it back; what's left over is tidied up
            if money[u] < price: continue
            if i not in held: money[u] -= price; held[i] = u          # the second message has the same number: nothing happens
            if broken or crash: money[held.pop(i)] += price; continue          # at once, or by the tidying up after 10 minutes
            held.pop(i); got[u] += 1
    return dict(pictures=sum(got.values()), free=free, lost=lost, left=len(held))
def two_phones(way, tries=200):          # the real thing: two threads, one account with exactly enough for one picture
    both = 0
    for k in range(tries):
        db = sqlite3.connect(f"file:c{way}{k}?mode=memory&cache=shared", uri=True, check_same_thread=False, isolation_level=None); db.execute("create table a(credits int)"); db.execute("insert into a values(10)"); L, gate, ok = threading.Lock(), threading.Barrier(2), []
        def press():
            gate.wait()
            if way == "look, then take":
                with L: c = db.execute("select credits from a").fetchone()[0]
                gate.wait()          # the other one looks as well before anybody has booked
                if c >= 10:
                    with L: db.execute("update a set credits = credits - 10")
                    ok.append(1)
            else:
                with L: n = db.execute("update a set credits = credits - 10 where credits >= 10").rowcount
                if n: ok.append(1)
        T = [threading.Thread(target=press) for _ in range(2)]; [t.start() for t in T]; [t.join() for t in T]; both += len(ok) == 2; db.close()
    return both / tries
if __name__ == "__main__":
    print("two phones at the same moment, credits for one picture (200 attempts): both get one"); [print(f"   {w:44} {two_phones(w):.0%}") for w in ("look, then take", "take only if enough's there (one command)")]
    print("\n20,000 orders: 2% break down, 1% are sent twice, 0.5% a restart in between\nway                                 | pictures | given away | paid, but nothing got or paid twice"); [print(f"{n:36}| {o['pictures']:8,} | {o['free']:10} | {o['lost']:6}") for n, k in (("take the credits afterwards", "afterwards"), ("take the credits before", "before"), ("set aside → book or give back", "aside")) for o in [shop(k)]]
