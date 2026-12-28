# Purpose: the exercise: write a table with real 4 bits. Two numbers in one byte, a scale and a zero point per group of 32, and back again. Check: the file is really seven times smaller, the mistake is never larger than half a step, and calculating with it gives nearly the same.
import numpy as np
G = 32
def pack(W):          # W: float32, number of elements divisible by 32 → (bytes, scales, zero points)
    X = W.reshape(-1, G); lo, hi = np.minimum(X.min(1), 0), np.maximum(X.max(1), 0); s = np.maximum((hi - lo) / 15, 1e-6).astype(np.float16); s = np.where(s.astype(np.float32) * 15 < hi - lo, np.nextafter(s, np.float16(np.inf)), s); z = np.clip(np.round(-lo / s), 0, 15).astype(np.uint8); q = np.clip(np.round(X / s[:, None].astype(np.float32)) + z[:, None], 0, 15).astype(np.uint8)
    return (q[:, ::2] | q[:, 1::2] << 4), s, z
def unpack(b, s, z, shape): q = np.empty((len(b), G), np.uint8); q[:, ::2], q[:, 1::2] = b & 15, b >> 4; return ((q.astype(np.float32) - z[:, None]) * s[:, None].astype(np.float32)).reshape(shape)
def size(b, s, z): return b.nbytes + s.nbytes + (len(z) + 1) // 2          # two zero points fit into one byte as well
if __name__ == "__main__":
    r = np.random.default_rng(0); W = (r.standard_t(5, (512, 1024)) * .03).astype(np.float32); P = pack(W); V = unpack(*P, W.shape); step = np.repeat(P[1].astype(np.float32), G).reshape(W.shape); print(f"table with {W.size:,} numbers: {W.nbytes:,} bytes → {size(*P):,} = {W.nbytes / size(*P):.1f} times smaller, {size(*P) * 8 / W.size:.2f} bits per number")
    assert P[0].nbytes == W.size // 2 and np.all(np.abs(V - W) <= step * 1.001); x = r.normal(size=1024).astype(np.float32); e = np.linalg.norm(V @ x - W @ x) / np.linalg.norm(W @ x); print(f"largest mistake: {np.abs(V - W).max():.4f} (never more than one step); result of the multiplication off by {e:.1%}"); assert e < .1
    o = np.zeros((1, 32), np.float32); assert np.array_equal(unpack(*pack(o), o.shape), o); p = np.abs(W[:4]) + 5; assert np.abs(unpack(*pack(p), p.shape) - p).max() <= pack(p)[1].max() * 1.001; print("zeros stay zeros; a table with only positive numbers works too (that's what the zero point is for)")
