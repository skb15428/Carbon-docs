# Purpose: measure the two speeds a user feels, time to the first piece and time per piece after it, as the question gets longer, and see what reusing a prompt does.
import statistics as st, os
from llama_cpp import Llama
import shop
from llmserve import start, stop, stream

vocab = Llama(f"{os.environ.get('LAB_MODELS','/home/claude/models')}/qwen3-0.6b-q4.gguf", vocab_only=True, verbose=False, n_ctx=8192)
pieces = lambda s: len(vocab.tokenize(s.encode()))
text = " ".join(d[3] for d in shop.DOCS.values()) * 3
def question(n_pieces, k):                          # a different first line each time, so nothing can be reused
    words = text.split(); lo, hi = 0, len(words)
    while lo < hi:
        mid = (lo + hi) // 2
        if pieces(" ".join(words[:mid])) < n_pieces: lo = mid + 1
        else: hi = mid
    return f"Ticket {k}. Using these notes:\n" + " ".join(words[:lo]) + "\nIn one line, what is the return window?"

p, url, _ = start(port=8021)
try:
    print(" question   first piece   per piece after it   pieces/s")
    for n in (50, 200, 800, 1600, 3200):
        runs = [stream(url, question(n, k), 32) for k in range(3)]
        ttft = st.median(r["ttft"] for r in runs); gap = st.median(g for r in runs for g in r["gaps"])
        print(f"{n:6} pieces  {ttft*1000:7.0f} ms   {gap*1000:9.1f} ms          {1/gap:5.1f}")
    q = question(3200, 99)
    a, b = stream(url, q, 32), stream(url, q, 32)    # the same long question twice in a row
    print(f"same 3,200-piece question again: first piece {a['ttft']*1000:,.0f} ms, then {b['ttft']*1000:,.0f} ms (its start was kept)")
finally:
    stop(p)
