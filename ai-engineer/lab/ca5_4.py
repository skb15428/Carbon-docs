# Purpose: somebody types “amount = total” with 12 keys in 1.8 seconds. Does every key send a request? We play it really, with asyncio: every key, wait for a pause, cancel what's outdated, reuse what fits. How many calculations, and is the suggestion there when he stops?
import asyncio, random
KEYS = [(.0, "a"), (.13, "am"), (.25, "amo"), (.36, "amou"), (.50, "amount"), (.62, "amount "), (.75, "amount ="), (.9, "amount = "), (1.35, "amount = t"), (1.47, "amount = to"), (1.6, "amount = tot"), (1.8, "amount = tota")]; TRUE = "amount = total_with_tax(items, city)"
class Server:
    def __init__(s): s.ms, s.calls = 0., 0
    async def suggest(s, text):          # 180 ms of work on the card, in slices: a cancelled request stops there
        s.calls += 1
        for _ in range(18): await asyncio.sleep(.01); s.ms += 10
        return TRUE[len(text):] if len(text) >= 9 else "…"
async def run(pause, cancel, reuse):
    S, job, shown, late = Server(), None, [], []; t0 = asyncio.get_event_loop().time(); now = lambda: asyncio.get_event_loop().time() - t0; cur = {"text": ""}; last = {"full": None}
    async def ask(text):
        if pause: await asyncio.sleep(pause)
        r = await S.suggest(text); last["full"] = text + r
        if cur["text"] == text: shown.append((now(), text))
        else: late.append(text)
    jobs = []
    for t, text in KEYS:
        await asyncio.sleep(max(0, t - now())); cur["text"] = text
        if reuse and last["full"] and last["full"].startswith(text) and last["full"] != text and len(text) >= 9: shown.append((now(), text)); continue          # he's typing just what stands there in grey already
        if cancel and job and not job.done(): job.cancel()
        job = asyncio.create_task(ask(text)); jobs.append(job)
    await asyncio.gather(*jobs, return_exceptions=True); t = [a for a, x in shown if x == KEYS[-1][1]]; return S.calls, S.ms, len(late), (t[0] - KEYS[-1][0]) * 1000 if t else None
if __name__ == "__main__":
    print("way                               | requests | ms on the card | too late | after the last key")
    for n, a in (("every key", (0, False, False)), ("wait for a pause of 75 ms", (.075, False, False)), ("+ cancel what's outdated", (.075, True, False)), ("+ reuse the grey text", (.075, True, True))): c, ms, late, t = asyncio.run(run(*a)); print(f"{n:33} | {c:8} | {ms:14.0f} | {late:8} | {'–' if t is None else f'{max(0, t):.0f} ms'}")
