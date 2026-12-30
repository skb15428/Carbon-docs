# Purpose: 200 billion passages, to be read in a mixed-up order, by 4,096 cards, and after a breakdown exactly at the same place. A list of the order would be 1.6 TB. The trick: a formula that says for every place which passage it is. Nothing to store, and everybody can work out his own.
import hashlib, random, time
def mixer(n, key):          # a secret stirring spoon (Feistel): place → passage, each exactly once, no list
    bits = max(2, (n - 1).bit_length()); bits += bits % 2; h = bits // 2; mask = (1 << h) - 1; f = lambda x, r: int.from_bytes(hashlib.blake2b(f"{key}-{r}-{x}".encode(), digest_size=8).digest(), "big") & mask
    def place(i):
        while True:
            a, b = i >> h, i & mask
            for r in range(4): a, b = b, a ^ f(b, r)
            i = a << h | b
            if i < n: return i          # outside? stir once more
    return place
class Reader:          # card `rank` of `world`; the whole state is ONE number: how far have all of them got together?
    def __init__(s, n, key, rank, world, at=0): s.p, s.rank, s.world, s.at, s.n = mixer(n, key), rank, world, at, n
    def next(s): i = s.at + s.rank; s.at += s.world; return s.p(i) if i < s.n else None
def crash(way, n=60_000, cards=64, seed=0):          # after two thirds a breakdown; go on with 56 cards. How many passages are read twice, how many never?
    r = random.Random(seed); seen = [0] * n
    if way == "each card its own share, from memory":          # starts its share again from the front, with a new order
        for c in range(cards): L = list(range(c, n, cards)); r.shuffle(L); [seen.__setitem__(i, seen[i] + 1) for i in L[:len(L) * 2 // 3]]
        for c in range(56): L = list(range(c, n, 56)); r.shuffle(L); [seen.__setitem__(i, seen[i] + 1) for i in L[:len(L) // 3]]
    else:
        R = [Reader(n, "run-1", c, cards) for c in range(cards)]
        for _ in range(n // cards * 2 // 3): [seen.__setitem__(i, seen[i] + 1) for q in R if (i := q.next()) is not None]
        at = R[0].at; R = [Reader(n, "run-1", c, 56, at) for c in range(56)]          # the one number's enough, also with fewer cards
        while True:
            I = [i for q in R if (i := q.next()) is not None]; [seen.__setitem__(i, seen[i] + 1) for i in I]
            if len(I) < 56: break
    return sum(s > 1 for s in seen) / n, sum(s == 0 for s in seen) / n
if __name__ == "__main__":
    p = mixer(100_000, "k"); assert len({p(i) for i in range(100_000)}) == 100_000; q = mixer(200_000_000_000, "run-1"); t = time.perf_counter(); L = [q(i) for i in range(2000)]; t = (time.perf_counter() - t) / 2000; print(f"200 billion passages, places 0 to 4 → {L[:5]}\neach exactly once (checked with 100,000), {t * 1e6:.0f} µs per place, 0 bytes stored instead of 1,600 GB")
    print("\nbreakdown after two thirds, on with 56 instead of 64 cards\nway                                   | read twice | never read"); [print(f"{w:38}| {a:10.1%} | {b:.1%}") for w in ("each card its own share, from memory", "the formula and one number") for a, b in [crash(w)]]
    print(f"\nhow much does a card need? 8,192 tokens × 2 bytes per second = 16 KB/s; all 4,096 together {4096 * 16384 / 1e6:.0f} MB/s. With pictures (200 KB each, 50 a second) {4096 * 50 * .2 / 1000:.0f} GB/s: there it gets serious")
