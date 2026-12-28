# Purpose: why does a new server take minutes? The parts of a cold start for a 70B model on 2 × H100, one after the other. Then with four improvements. Calculated with typical speeds.
P = [("get a machine from the cloud", 150.), ("fetch the container image (12 GB at 200 MB/s, unpack)", 85.), ("fetch the weights (70 GB from the object store, 0.5 GB/s)", 140.), ("weights from disk to the card (70 GB, 3 GB/s)", 23.), ("prepare the engine: memory, compile, test run", 60.), ("health check, load balancer", 20.)]
def total(p): return sum(s for _, s in p)
FIX = [("machine already there (warm pool)", 0, 2.), ("image already on the disk", 1, 5.), ("weights in 32 streams, straight to the card (4 GB/s)", 2, 18.), ("(falls away with that)", 3, 0.), ("saved compilation results", 4, 15.), ("health check every 2 s instead of 10", 5, 4.)]
if __name__ == "__main__":
    print("cold start, from the order to the first answer"); t = 0.
    for n, s in P: t += s; print(f"  {n:58} {s:4.0f} s   after {t / 60:3.1f} min")
    Q = [list(x) for x in P]; print("\nimprovements, one after the other")
    for n, i, s in FIX: Q[i][1] = s; print(f"  {n:58} → {total(Q):4.0f} s altogether")
    print(f"\nwhat happens in the meantime? with 5 questions a second too many: {int(5 * total(P)):,} people waiting after {total(P) / 60:.0f} minutes, {int(5 * total(Q))} after {total(Q):.0f} seconds")
