# Purpose: step 3: every caller must get his own answer. Sorting a batch by length saves padding, but then the answers must be put back in the right order. The test: each answer is the same as the text embedded alone.
import asyncio, random, numpy as np
from b16_1 import Batcher, embed_batch
import lab
def tokens(texts): return [len(e.ids) for e in lab._onnx("bge")[1].encode_batch(texts)]
def sorted_fn(fn, wrong=False):
    def run(texts):
        o = sorted(range(len(texts)), key=lambda i: tokens([texts[i]])[0]); out = fn([texts[i] for i in o])          # short ones together: less padding
        if wrong: return out          # the bug: the answers come back in the sorted order
        back = [None] * len(texts); [back.__setitem__(i, y) for i, y in zip(o, out)]; return back
    return run
r = random.Random(1); TEXTS = [" ".join(["refund"] * r.choice([3, 5, 8, 40, 120])) + f" question {i}" for i in range(160)]
async def check(fn):
    b = Batcher(fn, size=16, wait=.02); w = asyncio.create_task(b.run()); got = await asyncio.gather(*(b.submit(x) for x in TEXTS)); w.cancel()
    alone = np.concatenate([embed_batch([x]) for x in TEXTS]); return sum(float(g @ a) < .999 for g, a in zip(got, alone))
async def main():
    for name, f in (("plain batches", embed_batch), ("sorted, put back", sorted_fn(embed_batch)), ("sorted, NOT put back", sorted_fn(embed_batch, True))): print(f"{name:22} callers with someone else's answer: {await check(f):3} of {len(TEXTS)}")
    n = tokens(TEXTS); pad = lambda g: sum(max(n[i] for i in g) * len(g) for g in g_)
    groups = [list(range(i, i + 16)) for i in range(0, 160, 16)]; plain = sum(max(n[i] for i in g) * len(g) for g in groups); s = sorted(range(160), key=n.__getitem__); srt = sum(max(n[i] for i in s[k:k + 16]) * 16 for k in range(0, 160, 16))
    print(f"\npieces the model works on (with padding): batches as they come {plain:,}, the same texts sorted by length {srt:,}; real pieces {sum(n):,}")
asyncio.run(main())
