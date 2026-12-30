# Purpose: step 6: the whole client in one class (limit, timeout per try, deadline, retries with jitter that honour Retry-After, only for errors worth retrying), and tests with a fake transport: no server, no waiting, the clock is ours. Nine tests in milliseconds.
import asyncio, random, time, unittest, httpx
RETRY = {408, 429, 500, 502, 503, 504}
class LLM:
    def __init__(s, url, limit=16, timeout=10., deadline=30., tries=5, base=.25, cap=4., transport=None, sleep=asyncio.sleep, clock=time.monotonic, seed=None):
        s.url, s.gate, s.timeout, s.deadline, s.tries, s.base, s.cap, s.sleep, s.clock = url, asyncio.Semaphore(limit), timeout, deadline, tries, base, cap, sleep, clock; s.http = httpx.AsyncClient(transport=transport, timeout=timeout); s.r = random.Random(seed); s.log = []
    async def ask(s, body):
        end = s.clock() + s.deadline
        for k in range(s.tries):
            left = end - s.clock()
            if left <= 0: raise TimeoutError(f"gave up after {s.deadline} s and {k} tries")
            try:
                async with s.gate: r = await s.http.post(s.url, json=body, timeout=min(s.timeout, left))
            except httpx.TimeoutException: r = None
            code = r.status_code if r is not None else "timeout"; s.log.append(code)
            if r is not None and r.status_code == 200: return r.json()
            if r is not None and r.status_code not in RETRY: raise ValueError(f"{r.status_code}: {r.text[:80]} (not retried)")          # a wrong request stays wrong
            wait = s.r.uniform(0, min(s.cap, s.base * 2 ** k))          # doubling, with jitter, capped
            if r is not None and "retry-after" in r.headers: wait = max(wait, float(r.headers["retry-after"]))
            await s.sleep(min(wait, max(0, end - s.clock())))
        raise RuntimeError(f"no answer after {s.tries} tries: {s.log[-s.tries:]}")
class Clock:          # a pretend clock: sleeping only moves the hands
    def __init__(s): s.t = 0.; s.slept = []
    def now(s): return s.t
    async def sleep(s, d): s.t += d; s.slept.append(round(d, 3))
def played(*answers, seen=None):          # a pretend service: answers from a list, and it counts how many are in at once
    it = iter(answers); state = {"now": 0, "most": 0}
    async def handle(req):
        state["now"] += 1; state["most"] = max(state["most"], state["now"]); a = next(it); await asyncio.sleep(0)
        state["now"] -= 1
        if isinstance(a, Exception): raise a
        code, body, headers = a if len(a) == 3 else (*a, {}); return httpx.Response(code, json=body, headers=headers)
    return httpx.MockTransport(handle), state
def run(c): return asyncio.run(c)
class Client(unittest.TestCase):
    def make(s, *answers, **k): t, st = played(*answers); clk = Clock(); return LLM("http://fake/v1/chat", transport=t, sleep=clk.sleep, clock=clk.now, seed=1, **k), clk, st
    def test_ok_first_time(s): c, k, _ = s.make((200, {"text": "hi"})); s.assertEqual(run(c.ask({}))["text"], "hi"); s.assertEqual(k.slept, [])
    def test_503_then_ok(s): c, k, _ = s.make((503, {}), (503, {}), (200, {"text": "hi"})); run(c.ask({})); s.assertEqual(c.log, [503, 503, 200]); s.assertEqual(len(k.slept), 2)
    def test_honours_retry_after(s): c, k, _ = s.make((429, {}, {"retry-after": "3"}), (200, {})); run(c.ask({})); s.assertGreaterEqual(k.slept[0], 3)
    def test_400_is_not_retried(s): c, k, _ = s.make((400, {"error": "bad"})); s.assertRaises(ValueError, run, c.ask({})); s.assertEqual(c.log, [400])
    def test_gives_up_after_tries(s): c, k, _ = s.make(*[(503, {})] * 5); s.assertRaises(RuntimeError, run, c.ask({})); s.assertEqual(len(c.log), 5)
    def test_timeout_is_retried(s): c, k, _ = s.make(httpx.ReadTimeout("slow"), (200, {})); run(c.ask({})); s.assertEqual(c.log, ["timeout", 200])
    def test_waits_double_and_jitter(s): c, k, _ = s.make(*[(503, {})] * 5); s.assertRaises(RuntimeError, run, c.ask({})); s.assertTrue(all(w <= min(4, .25 * 2 ** i) for i, w in enumerate(k.slept))); s.assertEqual(len(set(k.slept)), len(k.slept))
    def test_deadline_stops_early(s): c, k, _ = s.make(*[(429, {}, {"retry-after": "20"})] * 5, deadline=30.); s.assertRaises((TimeoutError, RuntimeError), run, c.ask({})); s.assertLessEqual(k.t, 30.001)
    def test_limit_holds(s):
        c, k, st = s.make(*[(200, {})] * 50, limit=4)
        async def many(): await asyncio.gather(*(c.ask({}) for _ in range(50)))
        run(many()); s.assertLessEqual(st["most"], 4)
if __name__ == "__main__":
    t = time.perf_counter(); r = unittest.TextTestRunner(verbosity=2, stream=__import__("sys").stdout).run(unittest.defaultTestLoader.loadTestsFromTestCase(Client)); print(f"\n{r.testsRun} tests in {(time.perf_counter() - t) * 1000:.0f} ms; with a real service and real waiting the retry tests alone would take more than {3 + 4 + 0.25 + 0.5 + 1 + 2 + 4 + 30:.0f} s")
