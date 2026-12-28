# Purpose: two small models on one card. Three ways: take turns (time slicing), split firmly (MIG), or both at the same time without protection (MPS). A quick embedding service next to a heavy night job: how long do the embeddings take?
import numpy as np
def play(way, rate=20., own=8., job=120., share=2 / 7, n=8000, seed=0):          # ms: an embedding request takes 8 on the whole card; the neighbour's job comes in blocks of 120 ms and always has work
    r = np.random.default_rng(seed); t = np.cumsum(r.exponential(1000 / rate, n)); free, out = 0., []
    for a in t:
        s = max(a, free)
        if way == "alone": e = s + own
        elif way == "split": e = s + own / share          # its own two sevenths of the card, always
        elif way == "turns":          # takes turns with the neighbour every 100 ms (rough): 50 ms for you, 50 for him
            left, e = own, s
            while left > 0:
                p = e % 100.
                if p >= 50.: e += 100. - p; continue
                d = min(left, 50. - p); e += d; left -= d
        else: e = s + own * 1.9 + (r.random() < .25) * r.uniform(0, job)          # both at once: calculating power is shared, and now and then a large block of the neighbour's is in the way
        free = e; out.append(e - a)
    return np.quantile(out, [.5, .95, .99])
if __name__ == "__main__":
    print("20 embedding requests per second next to a job that always has work\nway                             | middle | slowest 5% | slowest 1%"); [print(f"{n:31} | {q[0]:3.0f} ms | {q[1]:7.0f} ms | {q[2]:7.0f} ms") for n, w in (("a card of its own", "alone"), ("firmly split (MIG, 2 of 7)", "split"), ("take turns (time slicing)", "turns"), ("both at once (MPS)", "both")) for q in [play(w)]]
    print("\nand if the neighbour needs too much memory? with MIG only he crashes, with the other two both do")
