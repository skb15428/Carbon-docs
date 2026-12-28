# Purpose: two ways to spread a model. Tensor parallel: every card has a slice of every layer, all calculate at the same time, but they have to agree 160 times per token. Pipeline: card 1 has layers 1 to 20, card 2 21 to 40 …: little to agree on, but one token has to go through all of them. Time per token and output for one and for 64 people, by cable.
W, BW, F, PT, L, D, KV = 70., 2010., .99e15, 140e9, 80, 8192, .328 / 1000          # one H100 (60% of the memory speed, 50% of the calculating speed)
LINK = {"NVLink": (450., 3e-6), "network 400 Gbit": (50., 15e-6), "network 100 Gbit": (12.5, 40e-6)}          # GB/s, and start-up time per message in seconds
def tensor(n, people, link): gb, lat = LINK[link]; b = people * D * 2 / 1e9; talk = 0 if n == 1 else 2 * L * (lat * (1 + n / 8) + 2 * b * (n - 1) / n / gb); return .002 + (W + people * 1200 * KV) / n / BW + people * PT / n / F + talk
def pipe(n, people, link): gb, lat = LINK[link]; g = people / n; stage = (W / n + g * 1200 * KV / n) / BW + g * PT / n / F + (0 if n == 1 else lat + g * D * 2 / 1e9 / gb); return .002 + n * stage          # n groups are on the road at the same time, one per station
if __name__ == "__main__":
    print("ms per token for each person (one card would need 88 GB, only as a comparison)\n" + f"{'':38} | 1 card | 2 cards | 4 cards | 8 cards")
    for p in (1, 64):
        for n, f in (("tensor", tensor), ("pipeline", pipe)):
            for l in LINK: print(f"{p:2} {'person' if p == 1 else 'people':6} {n:8} {l:19} | " + " | ".join(f"{f(k, p, l) * 1000:6.1f}" for k in (1, 2, 4, 8)))
    print("\nhow often do they have to agree? tensor: 160 times per token, pipeline with 4 cards: 3 times")
