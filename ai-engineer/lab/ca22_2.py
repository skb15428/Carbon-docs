# Purpose: an agent works for three hours, and after two and a half the machine goes. What's left? Three ways of saving after each step: not at all, copy the whole folder, or only what's changed. With real files: 1,500 of them in the folder, and three change per step.
import hashlib, os, random, shutil, tempfile, time
from pathlib import Path
def folder(seed=0):
    r = random.Random(seed); d = Path(tempfile.mkdtemp())
    for i in range(1500): p = d / f"lib{i % 40}/part{i}.bin"; p.parent.mkdir(exist_ok=True); p.write_bytes(r.randbytes(r.randrange(2_000, 60_000)))
    return d
def work(d, k): r = random.Random(100 + k); [(d / f"own{r.randrange(12)}.txt").write_text(f"step {k}: " + "result " * r.randrange(50, 3000)) for _ in range(3)]
class Saved:          # every content's stored once under its fingerprint; a state is only a list: path → fingerprint
    def __init__(s): s.store, s.known, s.states = {}, {}, []
    def save(s, d):
        L = {}
        for p in d.rglob("*"):
            if not p.is_file(): continue
            t = p.stat(); k = (str(p), t.st_mtime_ns, t.st_size)
            if k not in s.known: b = p.read_bytes(); h = hashlib.sha256(b).hexdigest(); s.store.setdefault(h, b); s.known[k] = h          # only looked at again if something's changed
            L[str(p.relative_to(d))] = s.known[k]
        s.states.append(L); return len(s.states) - 1
    def back(s, n): d = Path(tempfile.mkdtemp()); [((d / p).parent.mkdir(parents=True, exist_ok=True), (d / p).write_bytes(s.store[h])) for p, h in s.states[n].items()]; return d
def same(a, b): f = lambda d: {str(p.relative_to(d)): p.read_bytes() for p in d.rglob("*") if p.is_file()}; return f(a) == f(b)
def left(gap, n=20_000, hours=3., step=1 / 20, every=30., seed=0):          # how much work's lost: machines fall over every 30 h on average, `gap` steps between two saves (None: never saved)
    r = random.Random(seed); lost = 0.
    for _ in range(n):
        t = r.expovariate(1 / every)
        if t < hours: lost += t if gap is None else t % (gap * step)
    return lost / n * 60, None
if __name__ == "__main__":
    d = folder(); S = Saved(); A, B, full, copies = [], [], 0, []
    for k in range(20):
        work(d, k); t = time.perf_counter(); c = tempfile.mkdtemp(); shutil.copytree(d, c, dirs_exist_ok=True); A.append(time.perf_counter() - t); full += sum(p.stat().st_size for p in d.rglob("*") if p.is_file()); shutil.rmtree(c); t = time.perf_counter(); S.save(d); B.append(time.perf_counter() - t)
        if k == 11: twelve = Path(tempfile.mkdtemp()); shutil.copytree(d, twelve, dirs_exist_ok=True)
    size = sum(map(len, S.store.values())); print(f"1,500 files, 20 steps, three change per step\n\nway                | time per step | stored in all\nwhole folder       | {sorted(A)[10] * 1000:10.0f} ms | {full / 1e6:8.0f} MB\nonly what's changed| {sorted(B)[10] * 1000:10.0f} ms | {size / 1e6:8.0f} MB, of that new after the first step {(size - sum(map(len, [S.store[h] for h in set(S.states[0].values())]))) / 1e6:.2f} MB")
    t = time.perf_counter(); x = S.back(11); print(f"\nback to step 12: {(time.perf_counter() - t) * 1000:.0f} ms, exactly as it was: {same(x, twelve)}")
    print("\na run of 3 hours, a machine falls over every 30 hours on average: lost on average"); [print(f"   {n:22} {left(g)[0]:.2f} minutes per run") for n, g in (("never saved", None), ("every 10 steps", 10), ("after every step", 1))]
