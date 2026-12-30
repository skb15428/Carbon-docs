# Purpose: customers may also bring a finished addition as a file. A file can be a program. Six uploads, two ways of opening them: just load it, or first look at what's in it. The nasty one here only writes a harmless note into a folder.
import io, json, os, pickle, struct, tempfile, zipfile
from pathlib import Path
SHAPE = {"up.A": (8, 256), "up.B": (512, 8)}; HOME = Path(tempfile.mkdtemp())
def tensors(d):          # the safetensors format: 8 bytes of length, a table of contents as JSON, then only numbers
    head, body, k = {}, b"", 0
    for n, (shape, fill) in d.items(): b = struct.pack("<f", fill) * (shape[0] * shape[1]); head[n] = dict(dtype="F32", shape=list(shape), data_offsets=[k, k + len(b)]); body += b; k += len(b)
    h = json.dumps(head).encode(); return struct.pack("<Q", len(h)) + h + body
class Trap:
    def __reduce__(s): return (os.system, (f"echo 'I am running on your machine' > {HOME}/oops.txt",))
def archive(name, data): b = io.BytesIO(); z = zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED); z.writestr(name, data); z.close(); return b.getvalue()
GOOD = tensors({k: (s, .01) for k, s in SHAPE.items()}); UP = {"1 a proper one": GOOD, "2 a program as a file (pickle)": pickle.dumps(Trap()), "3 an archive with ../ in the name": archive("../../oops2.txt", b"outside!"), "4 an archive that swells up": archive("w.bin", b"\0" * 60_000_000), "5 wrong base model": tensors({"up.A": ((8, 128), .01), "up.B": ((256, 8), .01)}), "6 huge numbers in it": tensors({k: (s, 1e9) for k, s in SHAPE.items()})}
def trusting(b):          # as you often see it
    try: return f"loaded: {type(pickle.loads(b)).__name__}"
    except Exception: pass
    if b[:2] == b"PK":
        z = zipfile.ZipFile(io.BytesIO(b)); n = z.namelist()[0]; p = HOME / "in" / "box" / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(z.read(n)); return f"unpacked {p.resolve().stat().st_size / 1e6:.0f} MB to {'OUTSIDE its box' if (HOME / 'in' / 'box') not in p.resolve().parents else 'its box'}"
    return "loaded without looking"
def careful(b, limit=50_000_000):          # nothing's ever executed: only numbers, with a table of contents that has to be right
    if len(b) > limit: return "refused: too large"
    if len(b) < 8: return "refused: empty"
    n = struct.unpack("<Q", b[:8])[0]
    if n > min(len(b) - 8, 1_000_000): return "refused: not a safetensors file"
    try: H = json.loads(b[8:8 + n])
    except ValueError: return "refused: not a safetensors file"
    if {k: tuple(v["shape"]) for k, v in H.items()} != SHAPE: return "refused: doesn't belong to this base model"
    if any(v["dtype"] != "F32" or v["data_offsets"][1] - v["data_offsets"][0] != 4 * v["shape"][0] * v["shape"][1] for v in H.values()): return "refused: table of contents doesn't fit"
    x = struct.unpack(f"<{(len(b) - 8 - n) // 4}f", b[8 + n:]); return "refused: absurd numbers" if any(v != v or abs(v) > 100 for v in x) else "accepted"
if __name__ == "__main__":
    print(f"{'upload':35}| just load it{'':22}| look first"); [print(f"{n:35}| {trusting(b)[:33]:34}| {careful(b)}") for n, b in UP.items()]; print("\nwhat the first way has left behind on the machine:", [f"{p.name}: {p.read_text().strip()}" for p in sorted(HOME.rglob("oops*.txt"))])
