# Purpose: how much memory do the weights need? Number of parameters × bytes per parameter. Calculated from the building plan of real models, then checked with a model that's lying on this disk; and what's really in a file besides the pure numbers.
import os, numpy as np
from lab import DIR
def parameters(d, layers, heads, kv, ff, vocab, tied=False): h = d // heads; return layers * (d * heads * h * 2 + 2 * d * kv * h + 3 * d * ff) + d * vocab * (1 if tied else 2)          # attention (query, out, key, value), feed-forward (three tables), word list
PLAN = {"Llama 3.1 8B": (4096, 32, 32, 8, 14336, 128256), "Llama 3.1 70B": (8192, 80, 64, 8, 28672, 128256), "Llama 3.1 405B": (16384, 126, 128, 8, 53248, 128256)}
BYTES = {"FP32": 4, "FP16/BF16": 2, "FP8/INT8": 1, "INT4": .5}
if __name__ == "__main__":
    print(f"{'model':15} | parameters | " + " | ".join(f"{b:>9}" for b in BYTES)); [print(f"{n:15} | {parameters(*p) / 1e9:7.1f} bn | " + " | ".join(f"{parameters(*p) * b / 1e9:6.0f} GB" for b in BYTES.values())) for n, p in PLAN.items()]
    n = 28 * (1024 * 2048 * 2 + 2 * 1024 * 8 * 128 + 3 * 1024 * 3072) + 1024 * 151936; print(f"\nthe tiny model of this book (Qwen3 0.6B): {n / 1e6:.0f} million parameters")
    for f, bits in (("qwen3-0.6b-q4.gguf", 4), ("qwen3-0.6b-q3.gguf", 3)):
        if os.path.exists(f"{DIR}/{f}"): s = os.path.getsize(f"{DIR}/{f}"); print(f"  “{bits} bits” on paper {n * bits / 8 / 1e6:.0f} MB, file {s / 1e6:.0f} MB = {s * 8 / n:.1f} bits per parameter")
    from gguf import GGUFReader; T = {}; [T.__setitem__(t.tensor_type.name, T.get(t.tensor_type.name, 0) + int(np.prod(t.shape))) for t in GGUFReader(f"{DIR}/qwen3-0.6b-q4.gguf").tensors]; print("  because not everything has 4 bits: " + ", ".join(f"{k} {v / n:.0%} of the numbers" for k, v in T.items()))
