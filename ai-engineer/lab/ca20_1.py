# Purpose: five models, and each knows other settings. Somebody has set everything nicely and switches from one model to the next. What happens to the temperature the new one doesn't know? A screen built from a table against one built by hand. 2,000 random changes of model.
import random
KNOWS = {"fast": dict(temperature=(0, 2, 1), max=(1, 8_000, 1_000), stop=None), "clever": dict(max=(1, 32_000, 2_000), effort=("low", "medium", "high"), schema=None), "open": dict(temperature=(0, 1, .7), top_k=(1, 100, 40), max=(1, 4_000, 1_000), stop=None, seed=None), "vision": dict(temperature=(0, 1, 1), max=(1, 8_000, 1_000), image=None), "old": dict(temperature=(0, 2, 1), max=(1, 2_000, 500), stop=None)}          # numbers: from, to, starting value; words: the choices; None: anything
def valid(m, s): return [k for k, v in s.items() if k not in KNOWS[m] or (isinstance(KNOWS[m][k], tuple) and not (KNOWS[m][k][0] <= v <= KNOWS[m][k][1] if isinstance(KNOWS[m][k][0], (int, float)) else v in KNOWS[m][k]))]          # what would the model refuse?
def some(m, r): return {k: (r.choice(v) if isinstance(v, tuple) and isinstance(v[0], str) else (round(r.uniform(v[0], v[1]), 1) if k == "temperature" else r.randint(v[0], v[1])) if isinstance(v, tuple) else {"stop": ["END"], "schema": {"type": "object"}, "seed": 7, "image": "photo.png"}[k]) for k, v in KNOWS[m].items() if r.random() < .7}
def change(s, to):          # takes along what the new model knows, fits it in, and says what it couldn't take
    new, said = {}, []
    for k, v in s.items():
        if k not in KNOWS[to]: said.append(f"{k} isn't there with “{to}”"); continue
        rule = KNOWS[to][k]
        if isinstance(rule, tuple) and isinstance(rule[0], (int, float)) and not rule[0] <= v <= rule[1]: w = min(max(v, rule[0]), rule[1]); said.append(f"{k} {v} → {w}"); v = w
        new[k] = v
    return new, said
if __name__ == "__main__":
    r = random.Random(0); bad = lost = told = 0; N = 2000
    for _ in range(N): a, b = r.sample(list(KNOWS), 2); s = some(a, r); bad += bool(valid(b, s)); t = {k: v for k, v in s.items() if k not in valid(b, s)}; lost += len(t) < len(s); n, said = change(s, b); assert not valid(b, n); told += bool(said)
    print(f"{N} changes of model\n\nthe screen sends everything as before      : {bad / N:.0%} get an error from the new model\nit quietly leaves out what doesn't fit     : 0% errors, but in {lost / N:.0%} something's changed and nobody's told\nfrom the table: fits it in and says so     : 0% errors, {told / N:.0%} with a note")
    s = dict(temperature=1.6, max=6000, top_k=20); n, said = change(s, "open"); print("\n", s, "→ “open”:", n, "| note:", "; ".join(said)); n, said = change(s, "clever"); print("", s, "→ “clever”:", n, "| note:", "; ".join(said))
