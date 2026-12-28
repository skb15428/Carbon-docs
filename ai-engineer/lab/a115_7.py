# Purpose: a load balancer for language models as an exercise: work instead of number of requests, known beginnings, its own bookkeeping between two reports, slow start for new servers, and an honest “full”.
class Balancer:
    WRITE, GUESS, LIMIT, WARM = 8, 250, 120_000, 30.          # a written token counts like 8 read ones; guessed length of an answer; most work per server; seconds of slow start
    def __init__(s): s.S = {}
    def report(s, name, work, ready=True, now=0.):          # a server reports about once a second
        old = s.S.get(name); born = old["born"] if old and old["ready"] else now; s.S[name] = dict(work=work, sent=0, ready=ready, born=born, docs=old["docs"] if old else {})
    def cost(s, name, doc, inp): e = s.S[name]; return max(0, inp - e["docs"].get(doc, 0)) + s.WRITE * s.GUESS
    def choose(s, doc, inp, now=0.):
        best = None
        for n, e in s.S.items():
            if not e["ready"]: continue
            c = s.cost(n, doc, inp); share = min(1., .1 + .9 * (now - e["born"]) / s.WARM) if e["born"] else 1.; total = (e["work"] + e["sent"] + c) / share          # a fresh server counts as fuller than it is
            if e["work"] + e["sent"] + c <= s.LIMIT and (best is None or total < best[0]): best = (total, n, c)
        if best is None: return None          # everybody full: 429 with Retry-After
        _, n, c = best; e = s.S[n]; e["sent"] += c; e["docs"][doc] = inp; return n
if __name__ == "__main__":
    b = Balancer(); [b.report(n, w) for n, w in (("A", 50_000), ("B", 10_000), ("C", 90_000))]
    assert b.choose("x", 500) == "B"; print("least work, not fewest requests: B")
    got = [b.choose(f"q{i}", 20_000) for i in range(4)]; assert got.count("B") < 4 and len(set(got)) > 1; print("no news for a second, own bookkeeping:", got)
    b = Balancer(); [b.report(n, w) for n, w in (("A", 20_000), ("B", 15_000))]; b.S["A"]["docs"]["contract"] = 24_000; assert b.choose("contract", 24_200) == "A"; b.report("A", 100_000); assert b.choose("contract", 24_200) == "B"; print("known beginning: A. A much too full: B in spite of it")
    b.report("B", 0, ready=False); assert b.choose("y", 100) == "A"; b.report("A", 0, ready=False); assert b.choose("y", 100) is None; print("not ready: gets nothing")
    b = Balancer(); [b.report(n, 30_000, now=0.) for n in "AB"]; b.report("C", 0, now=100.); first = [b.choose(f"n{i}", 1000, now=101.) for i in range(12)]; assert 0 < first.count("C") < 9; print("new and empty: C gets", first.count("C"), "of 12, not all of them")
    b = Balancer(); b.report("A", 119_500); assert b.choose("z", 5000) is None; print("everybody full: said at once (429)")
