# Purpose: shadow traffic. Every real question also goes to the new version, but only the old one answers the customer. Tested: does the customer notice anything if the shadow is slow or crashes? And what if the shadow is allowed to really use its tools?
import asyncio, random, statistics as st, time
class Shadow:
    def __init__(s, live, new, share=1., limit=.5): s.live, s.new, s.share, s.limit, s.log, s.jobs = live, new, share, limit, [], set()
    async def ask(s, q, tools):
        t = time.perf_counter(); a = await s.live(q, tools); took = time.perf_counter() - t
        if random.random() < s.share: j = asyncio.create_task(s.copy(q, a)); s.jobs.add(j); j.add_done_callback(s.jobs.discard)          # started, not waited for
        return a, took
    async def copy(s, q, a):
        t = time.perf_counter()
        try: b = await asyncio.wait_for(s.new(q, ReadOnly()), s.limit)
        except Exception as e: b = f"<{type(e).__name__}>"
        s.log.append((q, a, b, time.perf_counter() - t))
class Real:
    paid = 0
    def refund(s, n): Real.paid += 1; return "paid"
class ReadOnly:
    def refund(s, n): return "paid (only pretended)"          # the shadow sees a plausible answer, nothing happens
async def old(q, tools): await asyncio.sleep(.03); return tools.refund(q) if "refund" in q else f"answer to {q}"
async def new(q, tools):
    await asyncio.sleep(.03 if "slow" not in q else 5); assert "crash" not in q, "bug"; return tools.refund(q) if "refund" in q else f"answer to {q}"
async def main():
    random.seed(1); Q = [f"question {i}" + (" refund" if i % 10 == 0 else " slow" if i % 10 == 1 else " crash" if i % 10 == 2 else "") for i in range(200)]
    async def both(q):          # the wrong way: the customer waits for old and new
        t = time.perf_counter(); await asyncio.gather(old(q, Real()), asyncio.wait_for(new(q, ReadOnly()), .5), return_exceptions=True); return time.perf_counter() - t
    print(f"customer waits, new version runs in the same request: {st.mean([await both(q) for q in Q[:40]]) * 1000:.0f} ms on average"); Real.paid = 0
    s = Shadow(old, new); T = [(await s.ask(q, Real()))[1] for q in Q]; print(f"customer waits, new version as a shadow:             {st.mean(T) * 1000:.0f} ms on average"); await asyncio.sleep(.7)
    bad = [x for x in s.log if x[2].startswith("<")]; print(f"\n{len(s.log)} pairs logged; same answer {sum(a == b or 'pretended' in b for _, a, b, _ in s.log)}, shadow crashed {sum('Assertion' in x[2] for x in bad)}, shadow too slow {sum('Timeout' in x[2] for x in bad)}; customers who noticed: 0\nrefunds really paid: {Real.paid} for {sum('refund' in q for q in Q)} requests")
    Real.paid = 0; [(await old(q, Real()), await new(q, Real())) for q in Q if "refund" in q]
    print(f"with real tools in the shadow: {Real.paid} refunds for {sum('refund' in q for q in Q)} requests, everybody gets the money twice")
asyncio.run(main())
