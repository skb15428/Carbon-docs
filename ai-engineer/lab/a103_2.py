# Purpose: the KV cache. For every token of a conversation the model keeps two rows of numbers per layer. Calculated by formula, then really measured: how much more memory does the tiny model need when more tokens are supposed to fit?
import gc, os
from lab import DIR
def kv_bytes(layers, kv, h, tokens, b=2): return 2 * layers * kv * h * tokens * b          # 2: key and value
M = {"Qwen3 0.6B": (28, 8, 128), "Llama 3.1 8B": (32, 8, 128), "Llama 3.1 70B": (80, 8, 128), "70B without GQA (64 heads)": (80, 64, 128)}
def rss(): return int(open("/proc/self/statm").read().split()[1]) * 4096
if __name__ == "__main__":
    print(f"{'KV cache, FP16':27} | per token | 4,000 tokens | 32,000 | 128,000"); [print(f"{n:27} | {kv_bytes(*m, 1) / 1024:6.0f} KB | {kv_bytes(*m, 4000) / 1e9:9.2f} GB | {kv_bytes(*m, 32000) / 1e9:3.1f} GB | {kv_bytes(*m, 128000) / 1e9:4.1f} GB") for n, m in M.items()]
    from llama_cpp import Llama; print("\nthe tiny model, really loaded: memory of the process"); last = None
    for n in (512, 4096, 16384, 32768):
        a = rss(); m = Llama(f"{DIR}/qwen3-0.6b-q4.gguf", n_ctx=n, n_threads=2, verbose=False, use_mmap=False); m("Hello", max_tokens=1); r = rss() - a; print(f"  room for {n:6,} tokens: {r / 1e6:5.0f} MB" + (f"   (+{(r - last[1]) / 1e6:.0f} MB for {n - last[0]:,} tokens = {(r - last[1]) / (n - last[0]) / 1024:.0f} KB each)" if last else "")); last = (n, r); m.close(); del m; gc.collect()
    print(f"  by formula: {kv_bytes(28, 8, 128, 1) / 1024:.0f} KB per token")
