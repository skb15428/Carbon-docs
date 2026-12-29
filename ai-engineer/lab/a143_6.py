# Purpose: content and structure separately. The trace says what happened, when and how long; the words lie somewhere else, cloaked, with a lock of their own and a shorter life. Who sees what, and what's still there after 10 days?
import hashlib
from a138_3 import Cloak
class Store:
    def __init__(s): s.traces, s.words, s.looked = [], {}, []
    def write(s, day, step, ms, text, name): k = hashlib.sha256(f"{day}{step}{text}".encode()).hexdigest()[:10]; s.traces.append(dict(day=day, step=step, ms=ms, tokens=len(text.split()), words=k)); s.words[k] = dict(day=day, cloaked=Cloak([name]).hide(text), raw=text)
    def clean(s, today): s.traces = [t for t in s.traces if today - t["day"] < 90]; s.words = {k: {**w, "raw": w["raw"] if today - w["day"] < 7 else None} for k, w in s.words.items() if today - w["day"] < 30}
    def read(s, key, who, why=None):
        w = s.words.get(key)
        if w is None: return "(expired)"
        if who == "on call" and why and w["raw"]: s.looked.append((who, key, why)); return w["raw"]
        return w["cloaked"] if who in ("developer", "on call") else "(no right to the contents)"
if __name__ == "__main__":
    S = Store(); S.write(1, "question", 0, "I'm Asha Kulkarni, 98220 13579, my mixer smokes.", "Asha Kulkarni"); S.write(1, "answer", 2140, "Please unplug it. We will ring 98220 13579.", "Asha Kulkarni"); k = S.traces[0]["words"]; print("the trace itself:", S.traces[0]); print("\ndashboard    :", S.read(k, "dashboard")); print("developer    :", S.read(k, "developer")); print("on call, with a reason:", S.read(k, "on call", "ticket 88: which number did we ring?")); print("written down :", S.looked)
    for d in (9, 40, 100): S.clean(d); print(f"\nday {d}: traces {len(S.traces)}, contents {S.read(k, 'on call', 'x')!r}", end="")
    print("\n\n7 days raw, 30 days cloaked, 90 days structure without words")
