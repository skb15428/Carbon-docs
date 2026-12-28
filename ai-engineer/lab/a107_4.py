# Purpose: the pages have run out, somebody has to get out. What's quicker: throw the notes away and read again later, or move them to the normal memory (CPU) and fetch them back? Calculated for a 70B model on 2 × H100, by length of the conversation and by cable.
from gpusim import GPU
g = GPU(); read = g.pt / g.flop          # seconds per token to read again
def move(tokens, gb_s, cards=2): return 2 * tokens * g.kv / 1000 / (gb_s * cards)          # out and back; every card moves its half over its own cable
if __name__ == "__main__":
    print("tokens  | read again | move out and back, PCIe 5 (55 GB/s per card) | fetch back only | from an SSD (12 GB/s per server)")
    for n in (500, 4000, 32000, 128000): print(f"{n:7,} | {n * read * 1000:7,.0f} ms | {move(n, 55) * 1000:41,.0f} ms | {move(n, 55) / 2 * 1000:12,.0f} ms | {n * g.kv / 1000 / 12 * 1000:,.0f} ms")
    print(f"\nper token: read again {read * 1e6:.0f} µs, move back {move(1, 55) / 2 * 1e6:.0f} µs: {read / (move(1, 55) / 2):.0f} times quicker\nbut reading again blocks the calculator for everybody, moving doesn't")
    room = 1000; print(f"1,000 GB of normal memory hold {room * 1000 / g.kv / 4000:,.0f} conversations of 4,000 tokens, the cards {g.room * 1000 / g.kv / 4000:.0f}")
