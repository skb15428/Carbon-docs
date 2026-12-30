# Purpose: does a 70-billion model fit on one card for fine-tuning? The bill in GB for LoRA and QLoRA, for the usual cards, and what still fits with longer texts.
from a129_4 import SIZES, lora, notes
from nf4 import bits
CARDS = {"RTX 4090 / 24 GB": 24, "L40S / 48 GB": 48, "H100 / 80 GB": 80, "H200 / 141 GB": 141}
def bill(c, how, r=16, texts=1, length=2048): return c["n"] * (bits(64, True) if how == "QLoRA" else 16) / 8 / 1e9, lora(c, r) * 16 / 1e9, notes(c, texts * length) / 1e9 * 2 + 1.5          # weights; what's learnt with Adam; notes, working space (generous)
if __name__ == "__main__":
    print("GB, 1 text of 2,048 tokens | weights | learning | notes, workspace | together")
    for n, c in SIZES.items():
        for how in ("LoRA", "QLoRA"): b = bill(c, how); print(f"{n:4} {how:21} | {b[0]:7.1f} | {b[1]:8.1f} | {b[2]:16.1f} | {sum(b):.0f}")
    print("\ncard             | " + " | ".join(f"{n} {h}" for n in SIZES for h in ("LoRA", "QLoRA"))); [print(f"{k:16} | " + " | ".join(f"{'fits' if sum(bill(c, h)) < g * .94 else '–':>{len(n) + len(h) + 1}}" for n, c in SIZES.items() for h in ("LoRA", "QLoRA"))) for k, g in CARDS.items()]
    c = SIZES["70B"]; print("\n70B QLoRA on 80 GB, longest group of texts:", next(t for t in (64000, 32000, 16000, 8000, 4000) if sum(bill(c, "QLoRA", length=t)) < 75), "tokens at once; on 48 GB:", next((t for t in (8000, 4000, 2048, 1024, 512) if sum(bill(c, "QLoRA", length=t)) < 45), "nothing"))
