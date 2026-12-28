# Purpose: how much memory is wasted if a place for the longest possible conversation is reserved for everybody? Three ways to hand out 70 GB: the maximum for each, exactly as much as needed but in one piece, and in small pages. How many people fit in, how much is empty?
import numpy as np
MB = .328; ROOM = 70_000 / MB          # tokens that fit into 70 GB (70B model)
def lengths(n, seed=0): r = np.random.default_rng(seed); return np.clip(r.lognormal(np.log(1500), .9, n), 50, 8192).astype(int)
def in_one_piece(steps=4000, seed=0):          # people come and go; each needs one connected piece: the first gap that's large enough. Whoever doesn't fit waits
    r = np.random.default_rng(seed); L = lengths(steps, seed); used, full = [], []
    for n in L:
        while True:
            gaps, at = [], 0
            for a, b, _ in sorted(used): gaps.append((at, a - at)); at = b
            gaps.append((at, ROOM - at)); g = next((g for g in gaps if g[1] >= n), None)
            if g: used.append((g[0], g[0] + n, n)); break
            full.append(sum(u[2] for u in used) / ROOM); used.pop(r.integers(len(used)))          # doesn't fit: somebody has to finish first
    return np.mean(full), len(used)
if __name__ == "__main__":
    L = lengths(20000); print(f"70 GB for notes = {ROOM:,.0f} tokens; conversations: middle {np.median(L):,.0f}, average {L.mean():,.0f}, at most 8,192\n\nhow it's handed out                | people at once | of the memory really used")
    n = int(ROOM / 8192); print(f"the maximum for everybody          | {n:14} | {L.mean() / 8192:.0%}"); u, k = in_one_piece(); print(f"exact, but in one piece            | {ROOM * u / L.mean():14.0f} | {u:.0%}")
    for p in (256, 16): need = np.ceil(L / p) * p; print(f"pages of {p:3} tokens                | {ROOM * .99 / need.mean():14.0f} | {L.mean() / need.mean() * .99:.0%}")
    print("\nand the length isn't even known beforehand: with “in one piece” you'd have to move everybody who grows")
