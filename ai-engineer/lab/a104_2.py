# Purpose: writing speed can be predicted: for every token all the weights have to be fetched from memory once. So tokens per second ≈ memory speed ÷ size of the model. Checked on this laptop with two sizes of the same model, then calculated for graphics cards.
import os, time, numpy as np
import lab
from a104_1 import measure
def memory(): a = np.ones(60_000_000, np.float32); b = np.empty_like(a); np.copyto(b, a); return max(a.nbytes / (lambda t: (float(a.sum()), time.perf_counter() - t)[1])(time.perf_counter()) for _ in range(5))          # reading speed, one core
if __name__ == "__main__":
    from llama_cpp import Llama; bw = memory(); print(f"reading from memory: {bw / 1e9:.1f} GB/s per core\n\nmodel      | size    | predicted (two cores) | measured")
    for f in ("qwen3-0.6b-q4.gguf", "qwen3-0.6b-q3.gguf"):
        if os.path.exists(f"{lab.DIR}/{f}"): m = Llama(f"{lab.DIR}/{f}", n_ctx=1024, n_threads=2, verbose=False); s = os.path.getsize(f"{lab.DIR}/{f}"); measure(32, 4, m); _, d = measure(100, 40, m); print(f"{f[6:-5]:10} | {s / 1e6:4.0f} MB | {2 * bw / s:12.0f} tokens/s | {1 / np.median(d):.0f} tokens/s")
    print("\n70B model in FP8 (70 GB), one user: upper limit = memory speed ÷ 70 GB"); [print(f"  {n:18} {b:5.1f} TB/s → at most {b * 1000 / 70:4.0f} tokens/s, realistically 60% = {b * 600 / 70:.0f}") for n, b in (("1 × H200", 4.8), ("2 × H100", 6.7), ("8 × H100", 26.8), ("1 × B300", 8.0), ("1 × Rubin", 22.0))]
    print("\nreading (prefill) hangs on calculating power: 1,000 tokens × 140 billion ÷ (2 × 1,979 trillion × 50%) =", f"{1000 * 140e9 / (2 * 1979e12 * .5) * 1000:.0f} ms on 2 × H100")
