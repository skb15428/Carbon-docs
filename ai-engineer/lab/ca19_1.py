# Purpose: an answer's finished: 812 tokens, and that has to get into the bill exactly once. Between the graphics card and the book lie four stations, and each can fall over at any moment. Four ways of passing it on, 50,000 answers, breakdowns everywhere.
import random, uuid
def pipe(way, n=50_000, seed=0, crash=.004, again=.02):          # crash: chance of a breakdown at each station; again: the queue delivers a message twice
    r = random.Random(seed); book, true, plain = {}, 0, 0
    def deliver(key, t):          # queue → worker → book
        nonlocal plain
        k = 1 + (r.random() < again)
        while k:
            k -= 1
            if way in ("own number per answer", "written down first + number"): book.setdefault(key, t)          # the same number a second time: nothing happens
            else: plain += t
            if r.random() < crash: k += 1          # the worker falls over after booking and before confirming: the queue delivers it again
    for i in range(n):
        t = int(r.lognormvariate(6, .8)); true += t
        if way == "count and forget":
            if r.random() > crash * 2: plain += t          # the counter in memory is gone if the machine falls over
        elif way in ("message without a number", "own number per answer"):
            if r.random() < crash: continue          # falls over between the last word and the message: nobody ever hears of it
            key = f"ans-{i}"; deliver(key, t)
            if r.random() < crash: deliver(key, t)          # sent, but no confirmation came: it's sent again
        else:          # first into a file on the disk (before the last word goes out), a messenger sends from there until it's confirmed
            key = f"ans-{i}"; deliver(key, t)
            while r.random() < crash: deliver(key, t)
    got = plain + sum(book.values()); lost = way in ("message without a number", "own number per answer"); return got / true - 1
def attempt_ids(n=50_000, seed=0, retry=.02): r = random.Random(seed); book, true = {}, 0; return (lambda: [true := 0, *(book.setdefault(str(uuid.UUID(int=r.getrandbits(128))), 500) for _ in range(n) for _ in range(1 + (r.random() < retry)))] and sum(book.values()) / (n * 500) - 1)()
if __name__ == "__main__":
    print("50,000 answers, every station falls over in 0.4% of the cases, the queue delivers 2% twice\n\nway                          | booked, compared with what's right"); [print(f"{w:29}| {pipe(w):+.2%}") for w in ("count and forget", "message without a number", "own number per answer", "written down first + number")]; print(f"{'number per attempt (wrong!)':29}| {attempt_ids():+.2%}   every repetition gets a new number, so it counts as a new answer")
    print("\nper month at ₹5 crore of turnover:"); [print(f"   {pipe(w):+.2%} = ₹{pipe(w) * 5e7:+,.0f}") for w in ("message without a number", "own number per answer")]
