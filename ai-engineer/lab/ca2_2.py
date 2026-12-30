# Purpose: how large does the index get? From pages to passages to bytes, once naively and once squeezed. And the two searches side by side: which one finds what the other misses?
from math import ceil
PASS = 400e6 * 2.2          # passages: 2.2 per page of 250 tokens
def index(dim, bytes_each, graph=0, copies=2, ram=1.): return PASS * (dim * bytes_each + graph) * copies * ram / 1e12
if __name__ == "__main__":
    print(f"{PASS / 1e6:,.0f} million passages\nvariant                                    | terabytes in memory | servers with 512 GB"); V = {"1024 numbers, 4 bytes, graph in memory": index(1024, 4, 160), "1024 numbers, 1 byte (int8)": index(1024, 1, 160), "512 numbers, 1 byte (Matryoshka)": index(512, 1, 160), "512 bits in memory, exact ones on disk": index(512, 1 / 8, 0, ram=1.15)}
    [print(f"{n:42} | {t:19.1f} | {ceil(t * 1000 / 400)}") for n, t in V.items()]; print(f"making the vectors once: ₹{PASS * 250 / 1e6 * 1.8 / 1e5:.0f} lakh at ₹1.8 per million tokens, {PASS / 900 / 50 / 3600:.0f} hours on 50 cards")
    A = {"“error 0x80070005”": (1, 0), "“how much leave with a newborn?” (document: “parental absence”)": (0, 1), "“contract KH-2291 clause 4”": (1, 0), "“who pays if the goods get wet?”": (0, 1), "“travel policy 2026”": (1, 1)}; print("\nquestion → found by words / by meaning"); [print(f"   {q:66} {'✓' if w else '✗'} / {'✓' if m else '✗'}") for q, (w, m) in A.items()]; print("so both, side by side, then a reranker over the best 100")
