# Purpose: “We take Monday.” Forty minutes later: “That won't work, then Friday.” Which decision stands in the notes? Three meetings with eight topics each, half of them changed later. A (small) model reads everything at once, or piece by piece, or topic by topic in the order of time.
import re, numpy as np
from lab import ask, embed
from meeting import TOPIC, meeting, text
def pick(t, topic): L = [(t.lower().rfind(o.lower()), o) for o in TOPIC[topic] if o.lower() in t.lower()]; return max(L)[1] if L else None
def whole(T, topics): return {t: pick(ask(f"Minutes of a meeting:\n{text(T)}\n\nWhat was finally decided about {t}? If it was changed later, only the last decision counts. Answer in a few words.", max_tokens=40), t) for t in topics}
def pieces(T, topics, n=22):          # each piece separately, then the results are put together
    P = [T[i:i + n] for i in range(0, len(T), n)]; out = {}
    for t in topics:
        A = [ask(f"Part of a meeting:\n{text(p)}\n\nWhat was decided about {t}? If nothing: say “nothing”. Answer in a few words.", max_tokens=30) for p in P if any(o in text(p) for o in TOPIC[t])]; S = "\n".join(f"- {a.strip()}" for a in A); out[t] = pick(ask(f"Notes from several parts of a meeting about {t}:\n{S}\n\nWhat was decided about {t}? Answer in a few words.", max_tokens=30), t)
    return out
def by_topic(T, topics, k=6):          # first collect all the sentences about a topic, then in the order of time; the last decision wins
    V = embed([t for _, t, _ in T]); out = {}
    for t in topics:
        i = np.sort(np.argsort(-(V @ embed([t], kind="query")[0]))[:k]); D = [T[j][1] for j in i if re.search(r"\b(we take|we change|we now go|then we)\b", T[j][1].lower()) and pick(T[j][1], t)]; out[t] = pick(D[-1], t) if D else None
    return out
if __name__ == "__main__":
    M = [meeting(s) for s in range(3)]; print(f"{len(M)} meetings, {sum(len(T) for T, *_ in M)} sentences, 24 topics, 12 of them changed later\n\nway                                | right | of the unchanged ones | of the changed ones | old decision in the notes")
    for n, f in (("everything at once", whole), ("piece by piece, then put together", pieces), ("by topic, in the order of time", by_topic)):
        ok = {True: [], False: []}; old = 0
        for T, F, _ in M:
            ch = {t for t in F if any(m == "change" and t in x for _, x, m in T)}; R = f(T, list(F))
            for t in F: ok[t in ch].append(R[t] == F[t]); old += t in ch and R[t] is not None and R[t] != F[t]
        print(f"{n:34} | {sum(ok[True]) + sum(ok[False]):2} of 24 | {sum(ok[False]):10} of {len(ok[False])} | {sum(ok[True]):8} of {len(ok[True])} | {old}", flush=True)
