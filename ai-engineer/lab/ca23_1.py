# Purpose: the answer comes word by word, and in the middle there's a card number, spread over seven pieces. Whoever checks each piece by itself doesn't see it. Whoever waits for the end hasn't got a stream any more. Hold back only what could be the beginning of something forbidden. 1,000 answers.
import random, regex
P = [regex.compile(p) for p in (r"\b(?:\d[ -]?){15}\d\b", r"\bsk-[a-z0-9]{20}\b", r"\b[A-Z]{5}\d{4}[A-Z]\b", r"\b[\w.]+@[\w-]+\.\w{2,}\b")]          # card, key, PAN, mail address
SECRET = lambda r: r.choice([" ".join(f"{r.randrange(10**4):04}" for _ in range(4)), "sk-" + "".join(r.choice("abcdef0123456789") for _ in range(20)), "".join(r.choice("ABCDEFGHJK") for _ in range(5)) + f"{r.randrange(10**4):04}" + r.choice("ABCD"), f"asha.{r.randrange(100)}@example.in"])
def answer(r): W = "the order was sent on Monday and should reach you by Friday if nothing goes wrong with 3 parcels in 2 boxes".split(); t = " ".join(r.choice(W) for _ in range(r.randrange(60, 160))); i = t.index(" ", r.randrange(100, 250)); s = SECRET(r); return t[:i] + " " + s + "," + t[i:], s
def pieces(t, r):          # as tokens come: 1 to 6 signs
    i = 0
    while i < len(t): k = r.randrange(1, 7); yield t[i:i + k]; i += k
def cut(t):
    for p in P: t = p.sub("[…]", t)
    return t
def each(S): return [(cut(x), 0) for x in S]          # every piece by itself
def end(S): L = list(S); return [("", len(L))] * (len(L) - 1) + [(cut("".join(L)), 0)]
def window(S, n):          # always hold back the last n signs
    b = ""; out = []
    for x in S:
        b = cut(b + x); k = max(0, len(b) - n); out.append((b[:k], len(b) - k)); b = b[k:]
    return out + [(cut(b), 0)]
def clever(S, most=60):          # hold back from where a forbidden thing could begin: the library says whether the end of the text is the beginning of a pattern
    b = ""; out = []
    for x in S:
        b += x; k = len(b)
        for p in P:
            for m in p.finditer(b, partial=True):
                if m.partial and len(b) - m.start() <= most: k = min(k, m.start())
                elif m.end() == len(b): k = min(k, m.start())          # complete, but it could still go on
        out.append((cut(b[:k]), len(b) - k)); b = b[k:]
    return out + [(cut(b), 0)]
if __name__ == "__main__":
    print("1,000 answers, each with one secret, in pieces of 1 to 6 signs (about 100 pieces a second)\n\nway                             | secret got out | first word after | held back, in the middle"); 
    for n, f in (("every piece by itself", each), ("wait for the end", end), ("always the last 20 signs", lambda S: window(S, 20)), ("always the last 60 signs", lambda S: window(S, 60)), ("only what could become something", clever)):
        r = random.Random(0); out = first = held = k = 0
        for _ in range(1000): t, s = answer(r); O = f(pieces(t, r)); out += s in "".join(a for a, _ in O); first += next(i for i, (a, _) in enumerate(O) if a) + 1; held += sum(h for _, h in O); k += len(O)
        print(f"{n:32}| {out / 1000:14.1%} | {first / 1000 * 10:13.0f} ms | {held / k:.0f} signs")
