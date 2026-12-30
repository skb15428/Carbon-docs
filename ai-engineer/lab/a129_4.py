# Purpose: how much memory does training need? For 8, 32 and 70 billion weights: train everything or only LoRA. What takes the space, and how many cards does that make?
import math
SIZES = {"8B": dict(d=4096, layers=32, ffn=14336, heads=32, kv=8, n=8.03e9), "32B": dict(d=5120, layers=64, ffn=27648, heads=40, kv=8, n=32.8e9), "70B": dict(d=8192, layers=80, ffn=28672, heads=64, kv=8, n=70.6e9)}
def lora(c, r, all_=True): kv = c["d"] * c["kv"] // c["heads"]; T = [(c["d"], c["d"]), (c["d"], kv), (c["d"], kv), (c["d"], c["d"])] + ([(c["d"], c["ffn"])] * 2 + [(c["ffn"], c["d"])] if all_ else []); return c["layers"] * sum(r * (i + o) for i, o in T)
def notes(c, tokens, saved=True): per = tokens * c["d"] * 2; return c["layers"] * per * (1 if saved else 12) + 12 * per          # what's kept for the way back; saved: only one state per layer (recompute the rest, topic 134)
def need(c, how="full", r=16, tokens=4 * 2048, bits=16):          # bytes: weights, gradients + Adam's two averages, notes
    learn = c["n"] if how == "full" else lora(c, r); return dict(weights=c["n"] * bits / 8, learning=learn * (2 + 8) if how == "full" else learn * 16, notes=notes(c, tokens))
if __name__ == "__main__":
    print("GB                    | weights | gradients + Adam | notes for the way back | together | cards with 80 GB")
    for n, c in SIZES.items():
        for how in ("full", "lora"): p = need(c, how); s = sum(p.values()) / 1e9; print(f"{n:4} {'everything' if how == 'full' else 'LoRA, rank 16':16} | {p['weights'] / 1e9:7.1f} | {p['learning'] / 1e9:16.1f} | {p['notes'] / 1e9:22.1f} | {s:8.0f} | {math.ceil(s / 74)}")
    c = SIZES["8B"]; n = lora(c, 16); print(f"\n8B, rank 16: {n:,} numbers to learn = {n / c['n']:.2%}; the file: {n * 2 / 1e6:.0f} MB instead of {c['n'] * 2 / 1e9:.0f} GB\nonly attention: {lora(c, 16, False):,}; rank 64, everywhere: {lora(c, 64):,}")
