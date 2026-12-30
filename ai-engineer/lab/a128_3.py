# Purpose: cleaning. A raw export of 2,000 examples with exact copies, near copies, wrong labels and broken lines: find them by calculation. And what do wrong labels and copies cost when you train on them?
import hashlib, json, re, numpy as np
from tune import NEW, TEST, keep, make, score, tuned
KEYS = {"name", "city", "item", "order", "kind", "wish"}
def raw(seed=3):          # 1,200 good ones, 400 exact copies, 250 near copies (only spaces and capitals differ), 100 labels that contradict the text, 50 broken
    r = np.random.default_rng(seed); G = make(1200, 1); X = [(m, a, "good") for m, a in G]; pick = lambda k: [G[i] for i in r.choice(len(G), k)]
    X += [(m, a, "copy") for m, a in pick(400)] + [(m.upper() if i % 2 else m.replace(" ", "  "), a, "near copy") for i, (m, a) in enumerate(pick(250))]
    for m, a in make(100, 2): d = json.loads(a); d["order"] = int(r.integers(1000, 9999)); X.append((m, json.dumps(d), "contradiction"))
    X += [(m, a[:int(r.integers(5, 40))], "broken") for m, a in make(50, 4)]; return [X[i] for i in r.permutation(len(X))]
def clean(X):
    seen, out, gone = set(), [], {}
    for m, a, truth in X:
        norm = re.sub(r"\W+", " ", m.lower()).strip(); h = hashlib.md5(norm.encode()).hexdigest()
        try: d = json.loads(a); why = "" if set(d) == KEYS else "keys missing"
        except ValueError: d, why = {}, "not readable"
        why = why or ("copy" if h in seen else "") or next((f"{k} isn't in the text" for k in ("name", "city", "item", "order") if str(d[k]).lower() not in norm), "")
        if why: gone.setdefault(why, []).append(truth); continue
        seen.add(h); out.append((m, a, truth))
    return out, gone
def spoil(T, p, seed=0): r = np.random.default_rng(seed); K = ["broken", "late", "wrong", "missing"]; return [(m, json.dumps(dict(json.loads(a), kind=K[r.integers(4)]))) if r.random() < p else (m, a) for m, a in T]          # p: share with a kind that was filled in blindly
kind = lambda s, T: sum(f'"kind": "{json.loads(a)["kind"]}"' in w for w, (_, a) in zip(s["out"], T)) / len(T)
if __name__ == "__main__":
    X = raw(); C, gone = clean(X); print(f"{len(X)} examples in, {len(C)} left; thrown out:"); [print(f"  {len(v):4} × {k:26} (really: {', '.join(f'{v.count(t)} {t}' for t in dict.fromkeys(v))})") for k, v in sorted(gone.items(), key=lambda t: -len(t[1]))]; print("of each group of copies the one that came first stays; wrong or broken ones that got through:", sum(t in ("contradiction", "broken") for *_, t in C))
    print("\ntrained with 1,600 examples            | field “kind” right"); T1 = make(1600, 1)
    for n, name, D in (("all labels right", "full-1600", T1), ("10% filled in blindly", "noise-10", spoil(T1, .1)), ("30%", "noise-30", spoil(T1, .3)), ("60%", "noise-60", spoil(T1, .6))): print(f"{n:39}| {kind(score(keep(name, lambda: tuned(data=D)), TEST), TEST):.0%}", flush=True)
    a = score(keep("copies", lambda: tuned(data=make(100, 1) * 16)), TEST); b = score(keep("full-1600", tuned), TEST); print(f"\n100 examples, each 16 times: {a['all']:.0%} of the tickets right, {a['field']:.0%} of the fields; 1,600 different ones: {b['all']:.0%}, {b['field']:.0%}")
