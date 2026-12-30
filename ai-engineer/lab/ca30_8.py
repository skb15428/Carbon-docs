# Purpose: solution to the exercise: read a search. “red kurta for mum under 1k” → kind, colour, for whom, price limit, rest. Typos and Hinglish included, and what isn't understood stays as text instead of being guessed.
import re
KIND = {"kurta": "kurta kurti", "saree": "saree sari sadi", "sandals": "sandals sandal chappal", "kettle": "kettle ketli", "bedsheet": "bedsheet chadar", "power bank": "powerbank", "shirt": "shirt kameez"}; COL = {"red": "red lal", "blue": "blue neela", "green": "green hara", "black": "black kala", "white": "white safed"}; WHO = {"women": "women woman ladies mum mom mother wife sister her", "men": "men man gents dad father husband brother him", "girls": "girls girl daughter", "boys": "boys boy son"}
flat = lambda D: {w: k for k, v in D.items() for w in v.split()}; K, C, W = flat(KIND), flat(COL), flat(WHO); FILL = set("for a an the my in with of me please chahiye ke ki ka liye rs inr rupees ₹ se".split())
def near(a, b):          # one mistake at most: letter wrong, missing, too many, two swapped
    if abs(len(a) - len(b)) > 1 or a[0] != b[0]: return False
    if len(a) == len(b): d = [i for i in range(len(a)) if a[i] != b[i]]; return len(d) <= 1 or (len(d) == 2 and d[1] == d[0] + 1 and a[d[0]] == b[d[1]] and a[d[1]] == b[d[0]])
    s, l = sorted((a, b), key=len); return any(l[:i] + l[i + 1:] == s for i in range(len(l)))
def read(q):
    q = q.lower().replace(",", ""); out = {"kind": None, "colour": None, "who": None, "max": None, "min": None, "rest": []}; num = r"₹?\s*(\d+(?:\.\d+)?)\s*(k\b|thousand\b|hazar\b)?"; val = lambda m: int(float(m[1]) * (1000 if m[2] else 1))
    for pat, key in ((r"(?:under|below|less than|upto|up to|max)\s*(?:rs\.?\s*|inr\s*)?" + num, "max"), (num + r"\s*(?:rs|rupees|inr|₹)?\s*se\s*(?:kam|niche)", "max"), (r"(?:over|above|more than|min)\s*(?:rs\.?\s*|inr\s*)?" + num, "min")):
        if m := re.search(pat, q): out[key] = val(m); q = q[:m.start()] + " " + q[m.end():]
    q = re.sub(r"power\s+bank", "powerbank", q)
    for w in re.findall(r"[a-z0-9-]+", q):
        if w in FILL: continue
        for key, D in (("kind", K), ("colour", C), ("who", W)):
            hit = D.get(w) or (next((D[v] for v in D if len(w) > 3 and len(v) > 3 and near(w, v)), None) if not (w in K or w in C or w in W) else None)
            if hit and out[key] is None: out[key] = hit; break
        else: out["rest"].append(w)
    return out
if __name__ == "__main__":
    T = {"red kurta for mum under 1k": ("kurta", "red", "women", 1000, []), "lal chappal gents 500 se kam": ("sandals", "red", "men", 500, []), "gren kurta": ("kurta", "green", None, None, []), "power bank 20000mah": ("power bank", None, None, None, ["20000mah"]), "KXA-2210": (None, None, None, None, ["kxa-2210"]), "silk saree above 2,000": ("saree", None, None, None, ["silk"]), "balck shrit for my husband": ("shirt", "black", "men", None, []), "something for cold feet": (None, None, None, None, ["something", "cold", "feet"]), "shirt under ₹799 blue": ("shirt", "blue", None, 799, [])}
    for q, (k, c, w, m, rest) in T.items(): r = read(q); print(f"{q:32} → {({a: b for a, b in r.items() if b})}"); assert (r["kind"], r["colour"], r["who"], r["max"], r["rest"]) == (k, c, w, m, rest), r
    assert read("silk saree above 2,000")["min"] == 2000 and read("kala chadar")["colour"] == "black" and read("")["rest"] == []; print("everything right")
