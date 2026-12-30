# Purpose: “gren kurta”, “lal chappal ladies ke liye”. A dictionary for typos, and one for mixed languages that nobody has written: it's learned from what people buy after typing a word. What does it repair, and what does it break?
import numpy as np, math
from collections import Counter, defaultdict
from bazaar import Shop, BM25, ndcg, words, HI, KIND
S = Shop(); T = [p["text"] for p in S.P]; B = BM25(T); VOC = Counter(w for p in S.P for w in words(p["title"]))
def dist(a, b):          # letters changed, left out, doubled, two swapped
    D = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]: D[i][j] = min(D[i][j], D[i - 2][j - 2] + 1)
    return D[-1][-1]
def nearest(w, voc, eager):          # eager: change everything that isn't in the titles; careful: only if it's clear
    C = [(dist(w, v), -c, v) for v, c in voc.items() if abs(len(v) - len(w)) < 3 and v[0] == w[0]]; C = sorted(x for x in C if x[0] <= (2 if len(w) > 5 or eager else 1)); return C[0][2] if C and (eager or len(w) > 3) else w
def learn(n=6000):          # what do people buy after typing this word? word → the property (kind, colour, material, for whom) that turns up much more often afterwards than usual
    r = np.random.default_rng(9); co, cw, ct = defaultdict(Counter), Counter(), Counter(); N = 0
    for q, I, st in S.queries(n, None, 21):
        if st in ("wish", "code"): continue
        f = S.fits(I); best = np.where(f == f.max())[0]
        for i in r.choice(best, min(2, len(best)), replace=False):
            t = {(a, S.P[i][a]) for a in ("kind", "colour", "material", "who") if S.P[i][a]}; N += 1; ct.update(t)
            for w in set(words(q)): cw[w] += 1; co[w].update(t)
    M = {}
    for w in cw:
        if w in VOC or cw[w] < 15: continue
        x, c = max(co[w].items(), key=lambda a: a[1] / cw[w] * math.log((a[1] / cw[w]) / (ct[a[0]] / N)))
        if c / cw[w] > .5 and c / cw[w] > 2.5 * ct[x] / N: M[w] = x
    return M
def seller(x): a, v = x; return " ".join(KIND[v][0]) if a == "kind" else {"women": "women ladies", "men": "men gents"}.get(v, v)          # the words sellers use for it
if __name__ == "__main__":
    M = learn(); print(f"learned from 6,000 searches with purchases: {len(M)} words, e.g. " + ", ".join(f"{a} → {M[a][1]}" for a in ("lal", "neela", "kala", "suti", "resham", "gents", "chappal", "joote", "dabba", "shatranj", "parda", "chadar") if a in M)); right = [M[h][1] == e for e, h in HI.items() if h in M]; print(f"colours, materials, persons: {sum(right)} of {len(right)} right")
    def rewrite(q, way):
        out = []
        for w in words(q):
            if w in VOC or any(c.isdigit() for c in w): out.append(w)
            elif "learned" in way and w in M: out.append(seller(M[w]))
            elif way != "as typed": known = {**VOC, **{a: 50 for a in M}} if "learned" in way else VOC; v = nearest(w, known, "eager" in way); out.append(seller(M[v]) if "learned" in way and v in M else v)
            else: out.append(w)
        return " ".join(out)
    Q = {s: S.queries(300, s, 31) for s in ("typo", "hinglish", "plain", "wish")}; print("\nfirst ten good? (nDCG)              | typos | Hinglish | exact words | wish | right words changed")
    for way in ("as typed", "eager", "careful", "careful + learned words"):
        R = {}; ch = 0
        for s, L in Q.items(): R[s] = np.mean([ndcg(np.argsort(-B(rewrite(q, way)), kind="stable"), S.fits(I)) for q, I, _ in L])
        for q, _, _ in Q["wish"] + Q["plain"]: a, b = words(q), rewrite(q, way).split(); ch += sum(x not in b for x in a) / len(a)
        print(f"{way:36}| {R['typo']:.2f}  | {R['hinglish']:.2f}     | {R['plain']:.2f}        | {R['wish']:.2f} | {ch / 600:.0%}")
    for q in ("gren kurta women", "lal chappal ladies ke liye", "keep water cold all day", "suti chadar"): print(f"   {q!r:32} eager: {rewrite(q, 'eager')!r:32} careful + learned: {rewrite(q, 'careful + learned words')!r}")
