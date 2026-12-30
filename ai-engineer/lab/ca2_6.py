# Purpose: 300,000 documents change every day. Do everything again, or only what's new? Fingerprints per passage show it. And three clocks: how quickly do a new page, a changed right and a deletion arrive?
import hashlib
fp = lambda t: hashlib.sha1(t.encode()).hexdigest()[:8]
def diff(old, new): o, n = {fp(p): p for p in old}, {fp(p): p for p in new}; return [p for h, p in n.items() if h not in o], [p for h, p in o.items() if h not in n]
if __name__ == "__main__":
    old = [f"§{i} Rule number {i} applies to everybody." for i in range(1, 41)]; new = old.copy(); new[4] = "§5 Rule number 5 applies to everybody except trainees."; new.insert(20, "§20a New: work from abroad for 20 days a year."); add, gone = diff(old, new)
    print(f"document with 40 passages, one changed, one new: {len(add)} vectors to make, {len(gone)} to remove, {len(new) - len(add)} stay"); day = 300_000 * 18; print(f"per day: all passages {day:,} vectors, only the changed ones {day * .06:,.0f}")
    print("\nwhat                 by a message from the source   safety net, nightly comparison   promised"); [print(f"{n:20} {a:30} {b:32} {c}") for n, a, b, c in [("new page", "3 minutes", "24 hours", "1 hour"), ("right taken away", "20 seconds", "checked again when showing", "1 minute"), ("document deleted", "20 seconds", "24 hours, with a list of proof", "5 minutes")]]
    a, b, c = 5e7, 4.99987e7, 21_000; print(f"\nnightly comparison: source {a:,.0f}, index {b:,.0f}, missing {a - b + c:,.0f}, too many in the index {c:,} ← those are the dangerous ones: deleted at the source, still findable")
