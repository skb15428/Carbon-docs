# Purpose: step 5: what it gains. Requests arrive at random, 60 to 180 a second. Without batching, with batches of at most 16 (waiting at most 10 ms), and with at most 64 (waiting 30 ms): how many are done a second, and how long the callers wait.
import asyncio, numpy as np
from b16_1 import Batcher, embed_batch, load
def p(x, q): return np.percentile(x, q) * 1000
async def main():
    embed_batch(["warm up"] * 8); print(f"{'arriving':>9} | {'one at a time':^24} | {'up to 16, 10 ms':^24} | {'up to 64, 30 ms':^24}\n{'per s':>9} | {'done/s   median   99%':^24} | {'done/s   median   99%':^24} | {'done/s   median   99%':^24}")
    for rate in (60, 100, 140, 180):
        row = []
        for size, wait in ((1, 0), (16, .010), (64, .030)): thr, lat = await load(Batcher(embed_batch, size, wait), rate, n=400, seed=rate); row.append(f"{thr:6.0f} {p(lat, 50):6.0f} ms {p(lat, 99):5.0f} ms")
        print(f"{rate:9} | " + " | ".join(row))
asyncio.run(main())
