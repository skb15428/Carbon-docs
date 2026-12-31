# Purpose: a real document set: the 162 System Design pages of this site, turned into clean sections and overlapping chunks with their page and heading kept, while the 2,920 interview questions written for those pages are held out as the eval set. Measures what cleaning removed, chunk sizes, duplicates, and that no eval question leaked into the index.
import collections, glob, hashlib, os, random
from sdcorpus import PAGES, chunks, load
secs, qs = load(); ch = chunks(secs)
raw = sum(os.path.getsize(p) for p in glob.glob(f"{PAGES}/*.html")); clean = sum(len(s["text"].encode()) for s in secs)
print(f"{len({s['page'] for s in secs})} pages, {raw / 2**20:.1f} MB of HTML → {clean / 2**20:.1f} MB of text ({clean / raw:.0%} kept: scripts, drawings, code, nav and buttons removed)")
print(f"{len(secs)} sections → {len(ch):,} chunks of up to 180 words, 40 overlapping; {sum(len(c['text'].split()) for c in ch):,} words in all")
sizes = collections.Counter(min(len(c["text"].split()) // 50 * 50, 150) for c in ch)
print("chunk sizes: " + ", ".join(f"{k}–{k + 49 if k < 150 else 180} words {v:,}" for k, v in sorted(sizes.items())))
dup = collections.Counter(hashlib.md5(c["text"].lower().encode()).hexdigest() for c in ch); twins = sum(v - 1 for v in dup.values() if v > 1)
print(f"chunks that are exact duplicates of another: {twins}")
per_page = collections.Counter(q["page"] for q in qs)
print(f"\nheld out for evaluation: {len(qs):,} interview questions with written answers, {min(per_page.values())}–{max(per_page.values())} per page")
leaked = sum(any(q["q"].lower() in c["text"].lower() for c in ch if c["page"] == q["page"]) for q in qs)
print(f"questions found word for word in the indexed text of their own page: {leaked} of {len(qs):,}")
c = random.Random(4).choice([c for c in ch if c["sid"] not in ("summary", "kit", "steps")])
print(f"\na chunk with its metadata: page={c['page']!r}, section={c['sid']!r}\n  “{c['ctx']}”: {c['text'][:220]}…")
q = random.Random(1).choice(qs); print(f"an eval question from {q['page']!r}: “{q['q']}”\n  written answer: “{q['a'][:160]}…”")
