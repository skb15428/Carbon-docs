# Purpose: a card can learn 3,000 pictures a second. If they arrive more slowly it waits, at ₹198 an hour. Really measured: 6,000 small files against a few large ones, unpacking, several helpers. And where's the thinnest place in the pipe with real camera data?
import numpy as np, os, io, tarfile, time, cv2, shutil, random
from concurrent.futures import ThreadPoolExecutor
from road import heap
D = "/tmp/clips"
def build(n=6000, per=1000):
    shutil.rmtree(D, ignore_errors=True); os.makedirs(D + "/one"); X, y, _ = heap(600, 3); big = [cv2.resize(x, (256, 256), interpolation=cv2.INTER_CUBIC) for x in X]; J = [cv2.imencode(".jpg", b, [1, 88])[1].tobytes() for b in big]
    for i in range(n): open(f"{D}/one/{i:06}.jpg", "wb").write(J[i % 600])
    for s in range(n // per):
        with tarfile.open(f"{D}/shard-{s:03}.tar", "w") as t:
            for i in range(s * per, (s + 1) * per): f = tarfile.TarInfo(f"{i:06}.jpg"); f.size = len(J[i % 600]); t.addfile(f, io.BytesIO(J[i % 600]))
    return n, len(J[0])
def fresh(): os.sync(); [os.posix_fadvise(f, 0, 0, os.POSIX_FADV_DONTNEED) or os.close(f) for f in [os.open(os.path.join(a, x), os.O_RDONLY) for a, _, F in os.walk(D) for x in F]]          # forget what's in the memory: otherwise we only measure the memory
def shuffled(shards, r, buf=1500):          # large files one after the other, mixed with a basket: out comes a random one, in goes the next
    L = list(shards); r.shuffle(L); B = []
    for s in L:
        with tarfile.open(s) as t:
            for m in t:
                x = (int(m.name[:6]), t.extractfile(m).read()); 
                if len(B) < buf: B.append(x); continue
                i = r.randrange(buf); yield B[i]; B[i] = x
    r.shuffle(B); yield from B
if __name__ == "__main__":
    n, size = build(); r = random.Random(0); tic = lambda f: (fresh(), time.perf_counter(), f(), time.perf_counter())[1::2]; dec = lambda b: cv2.imdecode(np.frombuffer(b, np.uint8), 1); order = list(range(n)); r.shuffle(order); sh = [f"{D}/shard-{s:03}.tar" for s in range(n // 1000)]; rate = lambda f: (lambda t: n / (t[1] - t[0]))(tic(f)); one = lambda i: open(f"{D}/one/{i:06}.jpg", "rb").read()
    a = rate(lambda: [one(i) for i in order]); b = rate(lambda: [x for x in shuffled(sh, r)]); c = rate(lambda: [dec(one(i)) for i in order]); d = rate(lambda: [dec(x) for _, x in shuffled(sh, r)])
    def many(w):
        with ThreadPoolExecutor(w) as ex: return [0 for _ in ex.map(lambda x: dec(x[1]).shape, shuffled(sh, r), chunksize=16)]
    e = rate(lambda: many(2)); print(f"{n:,} pictures of {size / 1000:.0f} KB, on this machine (2 processors)       | pictures a second\nonly read: {n:,} single files, mixed up                       | {a:,.0f}\nonly read: {len(sh)} large files + a basket of 1,500             | {b:,.0f}\nread and unpack: single files                               | {c:,.0f}\nread and unpack: large files                                | {d:,.0f}\n  … unpacked by two helpers                                 | {e:,.0f}")
    pos = [i for i, _ in shuffled(sh, r)]; k = np.corrcoef(np.arange(n), pos)[0, 1]; near = np.mean([abs(p - q) < 50 for p, q in zip(pos, pos[1:])]); print(f"well mixed? neighbours from the same 50: {near:.1%} (perfectly mixed {100 / n:.1%})"); shutil.rmtree(D)
    print("\na cluster with 256 cards, clips from 8 cameras, 40 samples a second per card, 12 MB per sample from the store, 24 pictures of 2 MP to unpack"); need = 256 * 40; P = {"store with 100 GB/s": 100e9 / 12e6, "network, 256 × 25 Gbit/s": 256 * 25e9 / 8 / 12e6, "unpacking on 64 × 96 processors (90 pictures/s each)": 64 * 96 * 90 / 24, "unpacking on the cards (2,000 pictures/s each)": 256 * 2000 / 24, "the cards themselves": need}; [print(f"   {k:55} {v:8,.0f} samples a second{'  ← too little' if v < need * .99 else ''}") for k, v in P.items()]; m = min(100e9 / 12e6, 256 * 25e9 / 8 / 12e6, need); print(f"   → cards busy {m / need:.0%}; the missing {1 - m / need:.0%} cost ₹{256 * 198 * 24 * 30 * (1 - m / need) / 1e5:.0f} lakh a month. With a copy on the servers' own disks: 100%")
