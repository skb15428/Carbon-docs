# Purpose: finding duplicate files in a folder tree: group by size first (no reading), then by a hash of the first 4 KB, and hash whole files only when both match. Compared with hashing every file, on 2,000 invented files with copies, same-size look-alikes, shared headers, empty files, a hard link and a symbolic link.
import hashlib, os, random, shutil, tempfile, time
from collections import defaultdict
root = tempfile.mkdtemp(prefix="b26_"); rng = random.Random(0); reads = {"bytes": 0}
def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "wb").write(data)
originals = []
for i in range(1_500):                                                         # photos and documents, 2 KB to 600 KB
    data = rng.randbytes(rng.choice([2_048, 40_000, 120_000, 600_000]) + rng.randrange(0, 3) * 1_000)
    p = f"{root}/{rng.choice(['photos', 'docs', 'backup/2025', 'backup/2026'])}/f{i}.bin"; write(p, data); originals.append((p, data))
for i, (p, data) in enumerate(rng.sample(originals, 300)): write(f"{root}/copies/c{i}.bin", data)            # 300 real copies
header = rng.randbytes(8_192)
for i in range(150): write(f"{root}/scans/s{i}.bin", header + rng.randbytes(112_000))                     # same size, same first 8 KB
for i in range(48): write(f"{root}/empty/e{i}.bin", b"")
os.link(originals[0][0], f"{root}/copies/hardlink.bin"); os.symlink(originals[1][0], f"{root}/copies/symlink.bin")

def files(top):
    for d, _, names in os.walk(top):
        for n in names:
            p = os.path.join(d, n)
            if not os.path.islink(p): yield p                                    # don’t follow links: a link is not a copy
def digest(p, limit=None):
    h, left = hashlib.blake2b(), limit
    with open(p, "rb") as f:
        while chunk := f.read(min(1 << 20, left) if left else 1 << 20):
            h.update(chunk); reads["bytes"] += len(chunk)
            if left is not None:
                left -= len(chunk)
                if left == 0: break
    return h.hexdigest()
def groups_naive(top):
    g = defaultdict(list)
    for p in files(top): g[digest(p)].append(p)
    return [sorted(v) for v in g.values() if len(v) > 1]
def groups_staged(top):
    by_size, same_file = defaultdict(list), set()
    for p in files(top):
        st = os.stat(p); key = (st.st_dev, st.st_ino)
        if key in same_file: continue                                           # a hard link: the same file, already counted
        same_file.add(key); by_size[st.st_size].append(p)
    out = []
    for size, ps in by_size.items():
        if len(ps) < 2: continue
        if size == 0: out.append(sorted(ps)); continue                           # all empty files are equal
        by_head = defaultdict(list)
        for p in ps: by_head[digest(p, 4096)].append(p)
        for hs in by_head.values():
            if len(hs) < 2: continue
            if size <= 4096: out.append(sorted(hs)); continue                    # the first 4 KB was the whole file
            by_full = defaultdict(list)
            for p in hs: by_full[digest(p)].append(p)
            out += [sorted(v) for v in by_full.values() if len(v) > 1]
    return out
total = sum(os.path.getsize(p) for p in files(root)); n = sum(1 for _ in files(root))
print(f"{n:,} files, {total / 2**20:,.0f} MB (plus 1 symbolic link, skipped)")
for name, fn in (("hash every file", groups_naive), ("size, 4 KB, then whole", groups_staged)):
    reads["bytes"] = 0; t0 = time.perf_counter(); g = fn(root); t = time.perf_counter() - t0
    extra = sum(len(x) - 1 for x in g)
    print(f"{name:23} {len(g):4} groups, {extra:4} extra copies  read {reads['bytes'] / 2**20:7.1f} MB  {t:5.2f} s")
g = groups_staged(root)
print(f"\nempty files: one group of {max(len(x) for x in g if os.path.getsize(x[0]) == 0)}; the hard link is reported by hashing every file: "
      f"{any('hardlink.bin' in p for x in groups_naive(root) for p in x)}, by the staged search: {any('hardlink.bin' in p for x in g for p in x)}")
print(f"the 150 scans: same size and the same first 8 KB, yet no two alike: {not any('/scans/' in x[0] for x in g)}")
print(f"space the copies waste: {sum(os.path.getsize(x[0]) * (len(x) - 1) for x in g) / 2**20:.0f} MB")
shutil.rmtree(root)
