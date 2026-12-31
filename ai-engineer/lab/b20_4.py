# Purpose: an exact-match cache: the same question with the same settings gets the stored answer, free and at once. Hit rate on a realistic stream, what lowers it, and the answers that go stale when the policy changes.
import asyncio, random, time, numpy as np
from providers import start_both
from gateway import Gateway, two_routes
import shop

north, south = start_both(); north.reset(ms=40, token_ms=1)
Q = [q for q, *_ in shop.Q]; P = np.array([1 / (k + 1) for k in range(len(Q))]); P /= P.sum()     # a few questions are asked very often
SYSTEM = {"role": "system", "content": "You answer for Kaveri Home."}
def typed(q, r):                                                     # how people really type the same question
    if r.random() < .5: q = q.lower()
    if r.random() < .5: q = q.rstrip("?")
    if r.random() < .3: q = q.replace(" ", "  ", 1)
    return q
norm = lambda q: " ".join(q.lower().rstrip("?").split())
async def run(variants=False, normalise=False, warm=0., n=1000, change_at=None, ttl=None, cache=True):
    gw = Gateway(two_routes(north, south), cache=cache, ttl=ttl); r = random.Random(1); north.reset(ms=40, token_ms=1); hit, cost, stale, ms = 0, 0., 0, {True: [], False: []}; t0 = time.time()
    for i in range(n):
        if i == change_at: north.cfg["version"] = 2                  # the returns policy is rewritten; answers change
        q = Q[r.choices(range(len(Q)), P)[0]]; q = typed(q, r) if variants else q; q = norm(q) if normalise else q
        res = await gw.chat(f"user{r.randrange(50)}", "large", [SYSTEM, {"role": "user", "content": q}], 60, .7 if r.random() < warm else 0.)
        hit += res["cached"]; cost += res["cost"]; ms[res["cached"]].append(res["ms"])
        stale += change_at is not None and i >= change_at and not res["text"].startswith("[north v2]")
    return hit / n, cost, np.median(ms[True]) if ms[True] else 0, np.median(ms[False]), stale, time.time() - t0
async def main():
    _, full_cost, *_ = await run(cache=False)
    print(f"1,000 requests, 60 questions, a few very popular; without a cache ₹{full_cost:.2f}")
    print(f"{'':36} | hits | cost vs none | answer: from cache / asked")
    for name, k in (("exact text, temperature 0", {}), ("20% sent with temperature 0.7", dict(warm=.2)), ("people type it differently", dict(variants=True)),
                    ("… normalised before the key", dict(variants=True, normalise=True))):
        h, c, mh, mm, *_ = await run(**k); print(f"{name:36} | {h:4.0%} | {c / full_cost:8.0%}    | {mh:4.1f} ms / {mm:4.0f} ms")
    print("\nthe policy changes after request 500:")
    for name, ttl in (("cache kept for ever", None), ("cache entries live 2 seconds", 2.)):
        h, c, _, _, s, t = await run(change_at=500, ttl=ttl)
        print(f"  {name:28}: hits {h:.0%}, {s} old answers served after the change (run took {t:.0f} s)")
asyncio.run(main())
