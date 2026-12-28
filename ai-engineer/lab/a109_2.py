# Purpose: what does rounding do to a real model? All 72 weight tables of a search model are rounded, with 8 down to 2 bits, with one scale for the whole table, one per row, and one per group of 32 numbers. How similar do the vectors stay, and does the search still find the right passage?
from quant import Bert, all_with, round_to, shop_test
if __name__ == "__main__":
    m = Bert(); r = shop_test(m); print(f"original, 32 bits: right passage in first place {r['first']} of {r['of']}, among the first 4: {r['four']}\n\nbits | scale per       | similar to the original | first place | among 4 | size")
    for b in (8, 6, 5, 4, 3, 2):
        for n, g in (("whole table", None), ("row", 0), ("group of 32", 32)): r = shop_test(m, all_with(m, lambda w: round_to(w, b, g))); print(f"{b:4} | {n:15} | {r['same']:23.3f} | {r['first']:11} | {r['four']:7} | {(b + (16 / 32 if g else 0)) / 32:.0%}")
    w = m.W[5, "up"]; print(f"\none table: middle size of a number {float(w.abs().median()):.3f}, the largest {float(w.abs().max()):.2f}: {float(w.abs().max() / w.abs().median()):.0f} times. With one scale for all of them, one outlier decides how coarse everybody else becomes")
