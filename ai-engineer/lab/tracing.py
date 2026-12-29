# tracing.py: a small tracer: every step of an answer notes when it began, how long it took, what it cost and whether something went wrong. Used by the pages 143 to 148.
import contextlib, contextvars, itertools, json, time
PRICE = {"large": (80, 400), "small": (9, 45), "embed": (2, 0), "none": (0, 0)}          # ₹ per million tokens: read, written
_now, _ids = contextvars.ContextVar("span", default=None), itertools.count(1)
class Tracer:
    def __init__(s): s.spans = []
    @contextlib.contextmanager
    def step(s, name, kind="step", **facts):
        up = _now.get(); d = dict(id=next(_ids), parent=up and up["id"], trace=up["trace"] if up else next(_ids), name=name, kind=kind, start=time.perf_counter(), error=None, **facts); t = _now.set(d)
        try: yield d
        except Exception as e: d["error"] = f"{type(e).__name__}: {e}"; raise
        finally: d["ms"] = (time.perf_counter() - d["start"]) * 1000; _now.reset(t); s.spans.append(d)
def rupees(d): a, b = PRICE.get(d.get("model"), (0, 0)); return (d.get("read", 0) * a + d.get("written", 0) * b) / 1e6
def tree(spans, root=None, depth=0, out=None):          # as a list of lines, indented
    out = [] if out is None else out
    for d in sorted((x for x in spans if x["parent"] == root), key=lambda x: x["start"]): out.append((depth, d)); tree(spans, d["id"], depth + 1, out)
    return out
def show(spans):
    L = tree(spans); t0 = min(d["start"] for d in spans)
    for depth, d in L: print(f"{'  ' * depth + d['name']:32} | {(d['start'] - t0) * 1000:7.0f} | {d['ms']:6.0f} ms | {d.get('read', ''):>5} → {d.get('written', ''):<4} | {f'₹{rupees(d):.4f}' if rupees(d) else '':8} | {'✗ ' + d['error'] if d['error'] else d.get('note', '')}")
