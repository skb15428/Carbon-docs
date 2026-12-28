# Purpose: a language model on your own laptop with llama.cpp (that's what's inside Ollama). Which settings bring what? Really measured: number of cores, how long the start takes, how much memory, reading and writing speed.
import gc, os, time
from lab import DIR
F = f"{DIR}/qwen3-0.6b-q4.gguf"
def rss(): return int(open("/proc/self/statm").read().split()[1]) * 4096 / 1e6
def measure(**k):
    from llama_cpp import Llama; a = rss(); t = time.perf_counter(); m = Llama(F, verbose=False, **k); start = time.perf_counter() - t; ids = m.tokenize(b"The shop sells kettles and mixers and ships them within a few days. ") * 24; m.eval(ids[:8]); m.reset(); t = time.perf_counter(); m.eval(ids[:300]); read = 300 / (time.perf_counter() - t); t = time.perf_counter(); [m.eval([m.sample(temp=0.)]) for _ in range(24)]; w = 24 / (time.perf_counter() - t); r = rss() - a; m.close(); del m; gc.collect(); return start, r, read, w
if __name__ == "__main__":
    print(f"file {os.path.getsize(F) / 1e6:.0f} MB, {os.cpu_count()} cores\n{'setting':44} | start  | memory  | reads      | writes"); measure(n_ctx=512, n_threads=2)
    for n, k in (("2 cores, room for 2,048 tokens", dict(n_ctx=2048, n_threads=2)), ("1 core", dict(n_ctx=2048, n_threads=1)), ("4 threads on 2 cores", dict(n_ctx=2048, n_threads=4)), ("room for 16,384 tokens", dict(n_ctx=16384, n_threads=2)), ("16,384, notes in 8 bits", dict(n_ctx=16384, n_threads=2, flash_attn=True, type_k=8, type_v=8)), ("read in portions of 32 instead of 512", dict(n_ctx=2048, n_threads=2, n_batch=32))): s, r, a, b = measure(**k); print(f"{n:44} | {s:4.1f} s | {r:4.0f} MB | {a:4.0f} tok/s | {b:3.0f} tok/s")
