# Purpose: 70 GB of weights: from where, how many streams, straight to the card or over the disk first? One after the other the times add up, in a pipeline only the slowest part counts.
GB = 70.
SOURCE = {"object store, 1 stream": .12, "object store, 32 streams": 4., "network disk": 1.2, "local SSD": 7., "normal memory (already there)": 45., "neighbour's card over 400 Gbit": 45.}          # GB per second
CARD = 45.          # to two cards over PCIe
if __name__ == "__main__":
    print(f"{'70 GB from':34} | first all to the disk, then to the card | in a pipeline, straight to the card"); [print(f"{n:34} | {GB / v + GB / 2.5 + GB / 7 if 'store' in n else GB / v + GB / CARD:32.0f} s      | {GB / min(v, CARD):6.0f} s") for n, v in SOURCE.items()]
    print("\nonly half as much: weights in 4 bits (38 GB) from the store in 32 streams:", f"{38 / 4:.0f} s\n20 servers at the same time from the store at 40 GB/s altogether: {20 * GB / 40:.0f} s each instead of {GB / 4:.0f}; from neighbour to neighbour (1 → 2 → 4 → 8 …): {5 * GB / 45:.0f} s for 32 servers")
    import os, time; from lab import DIR; f = f"{DIR}/qwen3-0.6b-q4.gguf"; s = os.path.getsize(f) / 1e9
    def read(drop):
        fd = os.open(f, os.O_RDONLY)
        if drop: os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
        t = time.perf_counter(); b = bytearray(1 << 22)
        while os.readv(fd, [b]): pass
        os.close(fd); return s / (time.perf_counter() - t)
    read(False); print(f"\nmeasured here, {s:.1f} GB: from the disk {read(True):.1f} GB/s, a second time (still in normal memory) {read(False):.1f} GB/s")
