# Purpose: footnotes that hold up. Way 1: write the report first and look for a suitable page for each sentence afterwards. Way 2: each note gets its page and quotation at once, and the sentence is written from the note. Which footnote really proves its sentence? 48 sentences.
import re, numpy as np
from cityweb import THING, index, pages, search, world
from ca11_3 import votes, weighed
def proves(p, c, v): return p["says"].get(c) == v          # does the page say just this about just this town?
if __name__ == "__main__":
    P, W = pages(), world(); V = index(P); C = [c for c in W if votes(P, c)][:48]; S = [(c, weighed(votes(P, c))) for c in C]; T = [THING[k][0].format(t=t, v=v) for (t, k), v in S]
    after = [search(t, P, V, 1)[0] for t in T]; a = np.array([proves(p, c, v) for p, (c, v) in zip(after, S)]); near = [c in p["says"] for p, (c, _) in zip(after, S)]
    note = [max((p for v2, p in votes(P, c) if v2 == v), key=lambda p: (p["kind"] == "office", p["year"], not p["copy"])) for c, v in S]; b = np.array([proves(p, c, v) for p, (c, v) in zip(note, S)])
    nums = lambda t: set(re.findall(r"\d+", t)); check = np.array([nums(t) <= nums(p["text"]) and all(w in p["text"] for w in re.findall(r"\b[A-Z][a-z]+(?:pur|gao|rol|iri|pet|nag|ali|kot|adi)\b", t)) for t, p in zip(T, after)])
    print(f"footnote looked for afterwards: {a.sum()} of {len(S)} prove their sentence ({sum(near) - a.sum()} pages talk about it but state another number)\nfootnote from the note:         {b.sum()} of {len(S)}\nsimple check “number and name are on the page”: finds {np.sum(~check & ~a)} of {np.sum(~a)} bad footnotes, complains about {np.sum(~check & a)} good ones, misses {np.sum(check & ~a)}")
    i = int(np.argmin(a)); print(f"\nexample: “{T[i]}”\n   footnote, looked for: {after[i]['text'][:150]}\n   footnote, from note:  {note[i]['text'][:150]}"); print(f"\nkinds of page behind the notes: office {sum(p['kind'] == 'office' for p in note)}, newspaper {sum(p['kind'] == 'newspaper' for p in note)}, blog {sum(p['kind'] == 'blog' for p in note)}; copies {sum(p['copy'] for p in note)}")
