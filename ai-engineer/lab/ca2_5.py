# Purpose: every sentence of the answer names its passage. Before anybody sees it, a check looks whether numbers, dates and names of the sentence really are in that passage, and whether there's anything to answer from at all.
import re
SRC = {1: ("Travel policy 2026, p. 4", "Hotel costs are refunded up to ₹6,500 per night. In Mumbai and Delhi up to ₹9,000."), 2: ("Travel policy 2026, p. 5", "Receipts have to be handed in within 30 days.")}
keys = lambda s: {w for w in re.findall(r"₹?\d[\d,.]*\d|\d+|[A-Z][a-z]{3,}", re.sub(r"\[\d\]", "", s))} - {"Hotel", "Receipts", "Please", "They"}
def check(answer, best=.8):
    if best < .45: return "“I can't find anything on that in the documents you may see.”"          # best hit too weak: don't answer at all
    out = []
    for s in re.split(r"(?<=[\]])\s+", answer.strip()):
        m = re.search(r"\[(\d)\]", s); src = SRC.get(int(m[1])) if m else None; miss = keys(s) - keys(src[1]) if src else {"no source"}
        out.append((not miss, s, src[0] if src else "–", miss))
    return out
if __name__ == "__main__":
    for ok, s, d, miss in check("In Mumbai up to ₹9,000 per night are refunded. [1] Receipts within 30 days. [2] Breakfast is refunded with ₹500. [1] In Delhi it's ₹6,500. [1]"): print(f"{'✓' if ok else '✗'} {s:55} {d}   {'not in there: ' + ', '.join(sorted(miss)) if miss else ''}")
    print("weak hit:", check("…", best=.31)); print("\nthe last one passes although it's wrong: ₹6,500 stands on the page, but not for Delhi → so a judge reads a sample as well")
