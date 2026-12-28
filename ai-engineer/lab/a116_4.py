# Purpose: a customer comes for the first time today. Where does his addition lie, and how long until the first token? Three storeys (card, normal memory, object store), a day with 500 customers, with and without fetching ahead when the page is opened. Plus: loading an addition, measured with our own model.
import numpy as np, time
from collections import OrderedDict
from a116_1 import lora
MB = lora(8192, 28672, 1024, 80); STEP = dict(card=0., memory=.05, store=MB / 1000 / .12 + .2, streams=MB / 1000 / 4 + .2)          # seconds: 1 stream of 0.12 GB/s, or many streams with 4 GB/s
def day(slots=32, memory=150, ahead=False, way="store", customers=500, visits=6000, seed=0):
    r = np.random.default_rng(seed); p = 1 / np.arange(1, customers + 1) ** .9; ev = [(t + k * r.uniform(20, 120), c) for t, c in zip(r.uniform(0, 36000, visits), r.choice(customers, visits, p=p / p.sum())) for k in range(r.integers(1, 6))]; card, mem, W = OrderedDict(), OrderedDict(), []; first = {}
    for t, c in sorted(ev):
        w = "card" if c in card else "memory" if c in mem else way
        W.append(max(0., STEP[w] - (4. if ahead else 0.))); first[w] = first.get(w, 0) + 1          # ahead: the page is open about 4 seconds before the first question comes
        for s, size in ((card, slots), (mem, memory)): s[c] = 1; s.move_to_end(c); len(s) > size and s.popitem(last=False)
    n = len(W); return {k: v / n for k, v in first.items()}, np.array(W)
if __name__ == "__main__":
    print(f"70B model, an addition has {MB:.0f} MB\nfrom where                         | until it's on the card"); [print(f"{n:34} | {STEP[k]:.2f} s") for n, k in (("already on the card", "card"), ("normal memory of the server", "memory"), ("object store, many streams", "streams"), ("object store, one stream", "store"))]
    print("\na day, 500 customers, 32 places on the card\nway                                       | card | memory | store | wait longer than 1 s")
    for n, k in (("150 additions in memory", {}), ("all 500 in memory (207 GB)", dict(memory=500)), ("150, many streams", dict(way="streams")), ("150, fetched when the page opens", dict(ahead=True))): f, w = day(**k); print(f"{n:41} | {f['card']:4.0%} | {f['memory']:6.0%} | {f.get('store', 0) + f.get('streams', 0):5.0%} | {(w > 1).mean():.1%}")
    import torch; from adapters import DIR, loaded
    M = loaded(); t = time.perf_counter(); a = torch.load(f"{DIR}/cache/lora-v1-kite.pt"); b = time.perf_counter(); M.put(3, a); print(f"\nmeasured with our small model: read from the disk {(b - t) * 1000:.1f} ms, put in {(time.perf_counter() - b) * 1000:.1f} ms, while the others go on calculating")
