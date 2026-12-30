# Purpose: “our score's gone up from 79 to 84!” In the meantime somebody's removed cases from the exam because they were “unclear”, and corrected others. Compared are two different exams. A platform that keeps every version of the exam finds that out by itself.
import hashlib, json, random
key = lambda c: hashlib.sha256(json.dumps([c["q"], c["right"]], ensure_ascii=False).encode()).hexdigest()[:10]
class Sets:
    def __init__(s): s.cases, s.versions = {}, {}
    def save(s, name, cases, why): K = [key(c) for c in cases]; s.cases.update(zip(K, cases)); v = f"{name}@{len([1 for n in s.versions if n.startswith(name)]) + 1}"; s.versions[v] = dict(keys=K, why=why); return v
    def changed(s, a, b): A, B = set(s.versions[a]["keys"]), set(s.versions[b]["keys"]); return dict(same=len(A & B), gone=len(A - B), new=len(B - A))
def compare(S, a, ra, b, rb):          # ra, rb: {key: right?}; only what was asked both times counts
    both = [k for k in S.versions[a]["keys"] if k in rb]; share = lambda r, K: sum(r[k] for k in K) / len(K); up, down = sum(rb[k] and not ra[k] for k in both), sum(ra[k] and not rb[k] for k in both); return share(ra, S.versions[a]["keys"]), share(rb, S.versions[b]["keys"]), share(ra, both), share(rb, both), up, down
if __name__ == "__main__":
    r = random.Random(3); S = Sets(); C = [dict(q=f"question {i}", right=f"answer {i}", hard=r.random()) for i in range(200)]; a = S.save("returns", C, "first version")
    can = lambda c, skill, seed: random.Random(f"{c['q']}{seed}").random() < min(.99, max(.05, skill + .75 * (.5 - c["hard"])))          # hard cases are missed more often
    ra = {key(c): can(c, .79, 1) for c in C}; D = [c for c in C if not (c["hard"] > .88 and r.random() < .75)]; D = [dict(c, right=c["right"] + " or more") if r.random() < .04 else c for c in D] + [dict(q=f"new {i}", right="x", hard=r.random() * .5) for i in range(12)]          # hard ones out, a few corrected, twelve easy ones in
    b = S.save("returns", D, "tidied up, unclear ones removed"); rb = {key(c): can(c, .79, 1) if key(c) in ra else can(c, .79, 2) for c in D}; flip = [k for k in rb if k in ra]; [rb.__setitem__(k, not rb[k]) for k in r.sample(flip, 9)]          # the same system, only nine answers fell out differently by chance
    x, y, p, q, up, down = compare(S, a, ra, b, rb); print(f"exam {a}: {x:.1%}   exam {b}: {y:.1%}   → “+{(y - x) * 100:.1f} points!”\n\nwhat's changed in the exam: {S.changed(a, b)} | reason given: {S.versions[b]['why']}\nonly the cases asked both times: {p:.1%} → {q:.1%} ({up} better, {down} worse)\nthe system hadn't changed at all")
    out = [c for c in C if key(c) not in rb]; print(f"\nthe cases that have gone: {sum(ra[key(c)] for c in out)} of {len(out)} were right before")
