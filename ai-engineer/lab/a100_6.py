# Purpose: tools during a call. Three seconds of silence feel like a broken line; so say something, and only then look it up. And: numbers heard wrong lead to the wrong order. What does reading them back bring? Measured with 24 order numbers over the telephone with noise.
import asyncio, re, time, numpy as np
from lab import speak
from voices import SMALL, noise, phone, text, words
async def tool(sec): await asyncio.sleep(sec); return "it arrives today"
async def turn(sec, filler):          # filler: from how much waiting on does the agent say something?
    t = time.perf_counter(); log = []; job = asyncio.create_task(tool(sec)); done, _ = await asyncio.wait({job}, timeout=filler)
    if not done: log.append((time.perf_counter() - t, "“One moment, I'm looking that up.”"))
    a = await job; log.append((time.perf_counter() - t, f"“{a}”")); return log
async def main():
    for sec in (.05, .3): [print(f"  tool takes {sec * 10:.1f} s, filler from {'never' if f is None else f'{f * 10:.1f} s'}: " + ", ".join(f"{t * 10:.1f} s {w}" for t, w in await turn(sec, f))) for f in (None, .07)]
DIGIT = {v: k for k, v in SMALL.items() if len(v) == 1}
def said(n): return " ".join(DIGIT[c] for c in n)
def digits(t): return "".join(c for w in words(t) for c in w if c.isdigit())
def heard(n, seed, v, db=3): a, rate = phone(noise(speak(f"My order number is {said(n)}.", v)[0], db, seed)); return digits(text(a, rate))
if __name__ == "__main__":
    print("when does the customer hear something? (times ×10 in the simulation)"); asyncio.run(main()); r = np.random.default_rng(0); N = ["".join(map(str, r.integers(0, 10, 4))) for _ in range(24)]; V = ["bm_george", "af_bella", "hm_omega", "am_michael"]
    first = [heard(n, i, V[i % 4]) for i, n in enumerate(N)]; ok = [a == n for a, n in zip(first, N)]; length = [len(a) != 4 for a in first]; again = [a if g else heard(n, 100 + i, V[i % 4]) for i, (n, a, g) in enumerate(zip(N, first, ok))]
    print(f"\n24 order numbers over the telephone, noise: {sum(ok)} right at the first attempt; wrong: " + ", ".join(f"{n}→{a or '–'}" for n, a, g in zip(N, first, ok) if not g)); print(f"  noticed by the length alone:                    {sum(l and not g for l, g in zip(length, ok))} of {24 - sum(ok)}\n  read back, the customer says no, spoken once more: {sum(a == n for a, n in zip(again, N))} of 24 right")
