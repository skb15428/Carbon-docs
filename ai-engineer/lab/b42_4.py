# Purpose: step 4: a project mock on one project, the refund-desk agent (B34), as a 45-minute round. The opening from its interview kit, timed; ten likely questions (B39's four challenges and the kit's five follow-ups, plus "what would you do differently"); which of them already have a prepared answer in the book, and how long each answer can be.
import contextlib, io, re
from bookdata import load
with contextlib.redirect_stdout(io.StringIO()): from b39_5 import D             # B39's prepared answers to the four challenges (its printout isn't needed)
page = next(t for t in load() if t["n"] == "B34")["page"]; WPM = 150
words = lambda t: set(re.findall(r"[a-z]{4,}", t.lower()))
def prepared(q):                                                                # a question counts as prepared if the page's Q&A has one sharing most of its words
    best = max(page["qa"], key=lambda x: len(words(q) & words(x[1])) / max(len(words(q)), 1)); share = len(words(q) & words(best[1])) / max(len(words(q)), 1)
    return best if share >= 0.5 else None
ROUND, OPEN, CLOSE = 45, 4, 3
Q = [(q, a) for q, a in D["b34"]] + [(q, None) for q in page["kit"]["fu"]] + [("What would you do differently?", None)]
s = len(page["kit"]["say"].split()) / WPM * 60
print(f"opening: the kit answer, {len(page['kit']['say'].split())} words, {s:.0f} s; the plan gives {OPEN} min, so there's room for a diagram")
per = (ROUND - OPEN - CLOSE) / len(Q); print(f"{len(Q)} questions in {ROUND - OPEN - CLOSE} min: {per:.1f} min each, about {per * 60 * 0.6:.0f} s of it yours")
ready = 0
for q, a in Q:
    src = "B39 challenge" if a else ("page Q&A" if prepared(q) else None); a = a or (prepared(q) or [None, None, None])[2]; ready += bool(a)
    print(f"  {q[:50]:50} {'ready (' + src + ')' if a else 'NOT PREPARED':24} {len(a.split()) / WPM * 60 if a else 0:4.0f} s")
print(f"prepared: {ready} of {len(Q)}; write the rest before the real round, each as claim, number, limit")
print("in the mock, the interviewer picks any question and asks the follow-up ladder: why → how do you know → at 10× → what would change your mind")
