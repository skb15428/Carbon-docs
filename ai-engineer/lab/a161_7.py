# Purpose: solution to the exercise: finds the point at which the better one of two options changes, for any two cost functions, and makes a sentence out of it.
def flip(a, b, lo, hi, steps=60):
    first = a(lo) <= b(lo)
    if (a(hi) <= b(hi)) == first: return None
    for _ in range(steps): m = (lo + hi) / 2; lo, hi = (m, hi) if (a(m) <= b(m)) == first else (lo, m)
    return hi
def say(na, a, nb, b, what, now, lo, hi):
    f = flip(a, b, lo, hi); w, l = (na, nb) if a(now) <= b(now) else (nb, na)
    return f"{w}, at {now:,} {what} it's the cheaper one; {l} never pays between {lo:,} and {hi:,}" if f is None else f"it depends on {what}: at {now:,} I'd take {w}, {'from' if f > now else 'below'} {f:,.0f} on rather {l} ({f / now:.1f} × today)"
if __name__ == "__main__":
    print(say("large model alone", lambda e: 1.10 + e * 0, "small first, then large", lambda e: .05 + .02 + e / 100 * 1.10, "% passed up", 30, 0, 100)); print(say("everything in the prompt", lambda p: p * 500 * 8e-6, "looking it up", lambda p: .08 + .12 + 0 * p, "pages", 12, 1, 5000)); print(say("prompt", lambda n: .21 * n, "fine-tuning", lambda n: 150_000 + .02 * n, "calls", 300_000, 1, 10**8))
    assert abs(flip(lambda x: x, lambda x: 10, 0, 100) - 10) < 1e-6 and flip(lambda x: x, lambda x: x + 1, 0, 100) is None
