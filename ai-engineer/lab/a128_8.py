# Purpose: solution to the exercise: split a data set by group (nobody stands on both sides), and a check that finds examples in the exam that are practically in the training as well.
import hashlib, re
def side(key, share=.2, salt="exam-1"): return "exam" if int(hashlib.sha256((salt + str(key)).encode()).hexdigest(), 16) % 10_000 < share * 10_000 else "train"          # calculated, not drawn: the same tomorrow, even if new examples come in
def split(rows, group, share=.2): out = {"train": [], "exam": []}; [out[side(group(r), share)].append(r) for r in rows]; return out
def pieces(t, n=4): t = re.sub(r"[\W\d]+", " ", t.lower()).strip(); return {t[i:i + n] for i in range(max(1, len(t) - n + 1))}          # numbers don't count: “order 4471” and “order 9902” are the same sentence
def leaks(train, exam, text, limit=.8):
    T = [pieces(text(r)) for r in train]; out = []
    for r in exam: p = pieces(text(r)); b = max((len(p & q) / len(p | q) for q in T), default=0.); out += [(round(b, 2), text(r))] if b >= limit else []
    return out
if __name__ == "__main__":
    R = [dict(who=w, text=f"{g} {w} here, order {n}. My {i} {p}.") for n, (w, g, i, p) in enumerate((w, g, i, p) for w in ("Asha", "Ravi", "Meera", "Imran", "Leela", "Omar", "Priya", "Anil", "Tara", "Dev") for g in ("Hi,", "Hello,") for i in ("kettle", "pan") for p in ("is broken", "has not arrived"))]
    a = split(R, lambda r: r["text"]); b = split(R, lambda r: r["who"]); same = lambda s: {r["who"] for r in s["train"]} & {r["who"] for r in s["exam"]}
    for n, s in (("by example", a), ("by person", b)): print(f"split {n:10}: {len(s['train'])} / {len(s['exam'])}, people on both sides: {len(same(s))}, nearly the same in the training: {len(leaks(s['train'], s['exam'], lambda r: r['text']))} of {len(s['exam'])}")
    assert not same(b) and split(R + [dict(who="Asha", text="new")], lambda r: r["who"])["exam"][:len(b["exam"])] == b["exam"]; print("new examples don't move anybody: Asha stays where she was")
