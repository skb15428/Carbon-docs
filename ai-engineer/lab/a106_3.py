# Purpose: somebody comes with 16,000 tokens. While the server reads them, nobody gets a token: the text of all the others stands still. Chunked prefill: read in portions, and write one token for everybody in between. How large should the portions be?
import numpy as np
from gpusim import Req, run, work
def scene(chunk): R = [Req(0, 800, 2000) for _ in range(20)] + [Req(5., 16000, 200, tag="long")]; run(R, chunk=chunk, until=60); gaps = [g for r in R if not r.tag for g in r.gaps]; long = next(r for r in R if r.tag); return max(gaps), np.median(gaps), long.first - long.t
print("20 people are being served, then somebody comes with 16,000 tokens\nportion | longest standstill for the others | first token for the long one")
for c in (None, 8192, 2048, 512, 128): a, m, f = scene(c); print(f"{str(c or 'all at once'):11} | {a * 1000:28.0f} ms | {f:.2f} s")
print(f"(normal gap between two tokens: {scene(512)[1] * 1000:.0f} ms)")
from gpusim import report
print("\nin everyday operation, 3 people per second:"); [print(f"  portion {str(c or 'all'):5}: longest gap in a text (slowest 5%) {q['stall'] * 1000:4.0f} ms, first token (slowest 5%) {q['ttft95']:.2f} s") for c in (None, 2048, 512) for q in [report(run(work(3, 200, 1), chunk=c, until=260), 200)]]
