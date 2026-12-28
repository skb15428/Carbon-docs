# Purpose: 300 customers, each with a fine-tuned version of the same model. A model of its own for each, or one base model plus small additions (LoRA)? Sizes, cards and money, and our own small model as a check.
def lora(d, ff, kv, layers, r=16, bytes_=2): return layers * r * (2 * (d + d) + 2 * (d + kv) + 3 * (d + ff)) * bytes_ / 1e6          # MB: additions on q, o (d → d), k, v (d → kv) and the three tables of the thinking part
if __name__ == "__main__":
    print("model | base    | one addition, rank 8 / 16 / 64 | 300 whole models | base + 300 additions")
    for n, gb, a in (("8B", 8, (4096, 14336, 1024, 32)), ("70B", 70, (8192, 28672, 1024, 80))): s = [lora(*a, r=r) for r in (8, 16, 64)]; print(f"{n:5} | {gb:4} GB | {s[0]:7.0f} / {s[1]:4.0f} / {s[2]:5,.0f} MB      | {300 * gb / 1000:13.1f} TB | {gb + 300 * s[1] / 1000:.0f} GB")
    print(f"\n8B, 300 customers, together 6 questions a second: 300 cards × ₹359 × 720 h = ₹{300 * 359 * 720 / 1e5:,.0f} lakh a month, or 2 cards with all the additions = ₹{2 * 359 * 720 / 1e5:.1f} lakh")
    from adapters import CUST, loaded, right, size; from spec import large
    M = loaded(); n = sum(a.numel() + b.numel() for a, b in M.get(0)); print(f"\nour own small model: base {size(large()):,} weights, one addition {n:,} ({n / size(large()):.1%})\nnext token right, texts of … | base only | with their own addition"); [print(f"{c:29} | {right(M, -1, c):9.0%} | {right(M, i, c):.0%}") for i, c in enumerate(CUST)]
