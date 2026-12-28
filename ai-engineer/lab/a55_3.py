# Purpose: moving to a new embedding model without downtime. Shows why vectors of two models must never be mixed, and an index that builds the new version next to the old one, tests it and then switches over in one step.
import numpy as np
rng = np.random.default_rng(0); N, D = 5000, 64; meaning = rng.normal(size=(N, D))                               # what the texts really mean
def model(name):                                                             # every model has its own coordinate system: same meaning, other numbers
    r = np.random.default_rng(sum(name.encode())); rot = np.linalg.qr(r.normal(size=(D, D)))[0]; noise = {"old": .9, "new": .5}[name]
    def embed(ids, query=False): v = meaning[ids] @ rot + noise * np.random.default_rng(int(query)).normal(size=(len(ids), D)); return v / np.linalg.norm(v, axis=1, keepdims=True)
    return embed
MODELS = {m: model(m) for m in ("old", "new")}; test = rng.choice(N, 500, replace=False)
hit = lambda index, name: float(((MODELS[name](test, True) @ index.T).argmax(1) == test).mean())
old, new = MODELS["old"](np.arange(N)), MODELS["new"](np.arange(N)); print(f"old index, old model: {hit(old, 'old'):.0%} | old index, new model for the questions: {hit(old, 'new'):.1%} | new index, new model: {hit(new, 'new'):.0%}")
half = old.copy(); half[:N // 2] = new[:N // 2]; print(f"half converted, mixed in one index: old questions {hit(half, 'old'):.0%}, new questions {hit(half, 'new'):.0%}")
class Index:
    def __init__(s, name): s.live, s.parts, s.log = name, {name: MODELS[name](np.arange(N))}, []
    def search(s, ids): return (MODELS[s.live](ids, True) @ s.parts[s.live].T).argmax(1)                          # question and index always with the same model
    def convert(s, name, batch=1000):
        s.parts[name] = np.zeros((N, D))
        for i in range(0, N, batch): ids = np.arange(i, min(i + batch, N)); s.parts[name][ids] = MODELS[name](ids); assert (s.search(test) == test).mean() > .5   # users go on searching in the old one
        s.log.append(f"{name}: {N} passages converted, live stays {s.live}")
    def switch(s, name):
        a, b = hit(s.parts[s.live], s.live), hit(s.parts[name], name)
        if b < a: raise ValueError(f"{name} is worse: {b:.0%} < {a:.0%}")
        s.log.append(f"live: {s.live} ({a:.0%}) -> {name} ({b:.0%}); the old index stays for a week"); s.live = name
x = Index("old"); x.convert("new"); x.switch("new"); print("\n".join(x.log))
for chunks in (1e5, 1e7, 1e9): t = chunks * 400; print(f"{chunks:13,.0f} passages × 400 tokens: {t * 10.8 / 1e6:12,.0f} rupees at ₹10.8 per million, {chunks * 1024 * 4 / 1e9:8,.1f} GB more memory during the change")
