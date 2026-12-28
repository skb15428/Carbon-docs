# Purpose: the exercise: writing with guesses, for any two models given as functions. Must write exactly what the large one would have written alone (greedy), never more than ordered, stop at the end sign even if it's in the middle of the guesses, and count how often the large model was called.
import random
def speculate(large, draft, start, n, k=4, end=None):          # large(ids) → for every place the next token; draft(ids) → its next token
    ids, calls, right, tried = list(start), 0, 0, 0; goal = len(start) + n
    while len(ids) < goal:
        g = []
        for _ in range(min(k, goal - len(ids) - 1)): g.append(draft(ids + g))
        out = large(ids + g); calls += 1; at = len(ids) - 1; ok = 0          # one call checks all the guesses at the same time
        while ok < len(g) and g[ok] == out[at + ok]: ok += 1
        new = g[:ok] + [out[at + ok]]; right += ok; tried += len(g)          # the right ones + one from the large model for free
        if end in new: return ids + new[:new.index(end) + 1], dict(calls=calls, right=right / max(1, tried))
        ids += new
    return ids, dict(calls=calls, right=right / max(1, tried))
def lookup(size=3, k=1):          # draft without a model: search for the last words further up in the text and suggest what came after them there
    def f(ids):
        for m in range(size, 0, -1):
            for i in range(len(ids) - m - 1, -1, -1):
                if ids[i:i + m] == ids[-m:]: return ids[i + m]
        return ids[-1]
    return f
if __name__ == "__main__":
    r = random.Random(0); T = {}; nxt = lambda c: T.setdefault(tuple(c[-3:]), r.choice("abcdefgh"))          # a pretend language: the next letter hangs on the last three
    large = lambda ids: [nxt(ids[:i + 1]) for i in range(len(ids))]; bad = lambda ids: r.choice("abcdefgh"); good = lambda ids: nxt(ids) if r.random() < .8 else "a"
    alone = list("abc")
    while len(alone) < 203: alone.append(nxt(alone))
    for name, d in (("good draft (80%)", good), ("bad draft (1 in 8)", bad), ("look it up in the text", lookup())): out, s = speculate(large, d, "abc", 200); assert out == alone; print(f"{name:24}: the same 200 letters, {s['calls']} calls instead of 200, {s['right']:.0%} of the guesses right")
    e = alone[50]; out, _ = speculate(large, good, "abc", 200, end=e); assert out == alone[:alone.index(e, 3) + 1]; out, s = speculate(large, good, "abc", 5, k=16); assert len(out) == 8; print("end sign in the middle of the guesses: stops right there; never more than ordered")
