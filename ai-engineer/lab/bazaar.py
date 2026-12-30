# bazaar.py: an invented Indian online shop with 2,600 products, written as sloppily as sellers write, and searches as people type them: exact, as a wish, in Hinglish, with typos. For each pair we know how well it really fits (0 to 3). Used by case study A30.
import numpy as np, re, math
from collections import Counter, defaultdict
#        kind: (words sellers use), (words people use, Hindi too), a wish, price, (materials), for whom?
KIND = {"kurta": (["kurta", "kurti", "ethnic top"], ["kurta", "kurti"], "something traditional to wear at a puja", 700, ["cotton", "silk", "rayon"], 1), "saree": (["saree", "sari"], ["saree", "sari", "sadi"], "six yards for my sister's wedding", 1500, ["cotton", "silk", "chiffon"], 0), "shirt": (["shirt", "formal shirt"], ["shirt", "kameez"], "what do I wear to a job interview", 800, ["cotton", "linen"], 1), "jeans": (["jeans", "denim trousers"], ["jeans", "denim pant"], "strong blue trousers for every day", 1200, ["denim"], 1), "sweater": (["sweater", "pullover"], ["sweater", "swetar"], "it's getting cold in Delhi", 900, ["wool", "acrylic"], 1), "jacket": (["jacket", "windcheater"], ["jacket", "jaket"], "for the motorbike in winter", 2000, ["leather", "nylon"], 1), "sandals": (["sandals", "slip-ons"], ["sandals", "chappal"], "open shoes for the beach", 500, ["leather", "rubber"], 1), "slippers": (["slippers", "house shoes"], ["slippers", "ghar ki chappal"], "my feet are cold at home", 300, ["wool", "rubber"], 1), "running shoes": (["running shoes", "sports shoes"], ["running shoes", "sports joote"], "I want to start jogging", 2200, ["mesh"], 1), "school shoes": (["school shoes", "uniform shoes"], ["school shoes", "school ke joote"], "he needs black ones for class", 800, ["leather"], 1),
        "kettle": (["electric kettle", "kettle"], ["kettle", "ketli"], "boil water for tea quickly", 1100, ["steel", "glass"], 0), "pressure cooker": (["pressure cooker", "cooker"], ["pressure cooker", "cooker"], "dal takes for ever on the stove", 1800, ["steel", "aluminium"], 0), "frying pan": (["frying pan", "tawa"], ["frying pan", "tawa"], "my dosa always sticks", 700, ["iron", "non-stick"], 0), "lunch box": (["lunch box", "tiffin"], ["lunch box", "tiffin", "dabba"], "take my food to the office", 450, ["steel", "plastic"], 0), "water bottle": (["water bottle", "flask"], ["water bottle", "pani ki bottle"], "keep water cold all day", 400, ["steel", "plastic"], 0), "rolling pin": (["rolling pin", "belan"], ["rolling pin", "belan"], "make round chapatis", 200, ["wood", "steel"], 0), "bedsheet": (["bedsheet", "bed linen"], ["bedsheet", "chadar"], "new cover for a double bed", 800, ["cotton"], 0), "curtain": (["curtain", "drapes"], ["curtain", "parda"], "the sun wakes me at five", 900, ["cotton", "polyester"], 0),
        "phone case": (["phone case", "back cover"], ["phone case", "mobile cover"], "I keep dropping my mobile", 300, ["silicone", "leather"], 0), "power bank": (["power bank", "portable charger"], ["power bank"], "my phone dies on the train", 1300, ["aluminium"], 0), "earphones": (["earphones", "headset"], ["earphones", "earfone"], "listen to music without annoying anybody", 900, ["plastic"], 0), "chess set": (["chess set", "chess board"], ["chess set", "shatranj"], "a clever present for a ten year old", 600, ["wood", "plastic"], 0), "cricket bat": (["cricket bat", "willow bat"], ["cricket bat", "balla"], "for playing in the street with friends", 1000, ["willow"], 0)}
HI = {"red": "lal", "blue": "neela", "green": "hara", "black": "kala", "white": "safed", "yellow": "peela", "pink": "gulabi", "cotton": "suti", "silk": "resham", "steel": "steel", "wood": "lakdi", "leather": "chamda", "wool": "oon", "women": "ladies", "men": "gents", "girls": "ladki", "boys": "ladka"}; COLOUR = ["red", "blue", "green", "black", "white", "yellow", "pink"]; WHO = ["women", "men", "girls", "boys"]; BRAND = "Asara Bindu Chandni Dhruva Ekta Falguni Girnar Himal Indus Jyoti Kaveri Lotus Mayur Nakshi Omkar Pavan Rangoli Sagar Tarang Usha".split(); ALSO = {"sandals": "slippers", "slippers": "sandals", "running shoes": "school shoes", "sweater": "jacket", "jacket": "sweater", "bedsheet": "curtain", "kettle": "water bottle"}
class Shop:
    def __init__(s, n=2600, seed=0):
        r = s.r = np.random.default_rng(seed); K = list(KIND); s.P = []
        for i in range(n):
            k = K[r.integers(len(K))]; w, _, _, price, mat, who = KIND[k]; p = dict(id=i, kind=k, colour=COLOUR[r.integers(7)], material=mat[r.integers(len(mat))], who=WHO[r.integers(4)] if who else "", brand=BRAND[r.integers(20)], code=f"{'KXPT'[r.integers(4)]}{'ABRZ'[r.integers(4)]}-{r.integers(1000, 9999)}", price=round(price * math.exp(r.normal(0, .45)) / 10) * 10 - 1); q = r.normal(); p["good"] = q; p["rating"] = round(float(np.clip(3.9 + .45 * q + .25 * r.normal(), 1.5, 5)), 1); p["sold"] = int(np.exp(2.2 + .7 * q + 1.1 * r.normal())); s.P.append(p); say = lambda w_: "" if r.random() < .15 else w_          # 15% of the sellers forget something
            p["title"] = re.sub(" +", " ", f"{p['brand']} {say(p['colour'])} {say(p['material'])} {w[r.integers(len(w))]} {('for ' + say({'women': ['women', 'ladies'], 'men': ['men', 'gents'], 'girls': ['girls'], 'boys': ['boys']}[p['who']][0 if r.random() < .6 else -1])) if who else ''}").strip().removesuffix(" for"); p["text"] = f"{p['title']}. {p['code']}. " + ["Best quality, free delivery.", "Easy to clean, long life.", "Latest design 2026, gift pack.", "Made in India, one year of guarantee."][r.integers(4)]
        s.price = np.array([p["price"] for p in s.P]); s.good = np.array([p["good"] for p in s.P])
    def queries(s, n, style=None, seed=1):          # → (text, intention, style)
        r = np.random.default_rng(seed); out = []
        for _ in range(n):
            t = s.P[r.integers(len(s.P))]; st = style or ["plain", "plain", "plain", "code", "wish", "hinglish", "typo"][r.integers(7)]; k = t["kind"]; I = dict(kind=k); say = KIND[k][1]
            if st == "code": out.append((t["code"].lower() if r.random() < .5 else t["code"], dict(id=t["id"]), st)); continue
            if st == "wish": out.append((KIND[k][2], I, st)); continue
            for a, p in (("colour", .6), ("material", .35), ("who", .7)):
                if t[a] and r.random() < p: I[a] = t[a]
            h = (lambda w: HI.get(w, w)) if st == "hinglish" else (lambda w: w); kw = say[-1] if st == "hinglish" else say[0]; q = " ".join(x for x in (h(I.get("colour", "")), h(I.get("material", "")), kw, (h(I["who"]) + " ke liye" if st == "hinglish" else I["who"]) if "who" in I else "") if x); out.append((typo(q, r) if st == "typo" else q, I, st))
        return out
    def fits(s, I): return np.array([3 * (p["id"] == I["id"]) if "id" in I else (0 if p["kind"] != I["kind"] and ALSO.get(I["kind"]) != p["kind"] else 1 if p["kind"] != I["kind"] else max(1, 3 - sum(p[a] != I[a] for a in ("colour", "material", "who") if a in I))) for p in s.P])          # 3 fits, 2 one thing's different, 1 the right kind or something similar, 0 no
def typo(q, r):
    c = list(q); i = [j for j, x in enumerate(c) if x.isalpha() and j > 0]
    for _ in range(1 + (len(q) > 14 and r.random() < .5)):
        j = i[r.integers(len(i))]; k = r.integers(4); j = min(j, len(c) - 2)
        if k == 0: c[j], c[j + 1] = c[j + 1], c[j]
        elif k == 1: c[j] = ""
        elif k == 2: c[j] = c[j] * 2
        else: c[j] = {"a": "e", "e": "i", "i": "e", "o": "u", "u": "o", "t": "r", "r": "t", "k": "c", "s": "z"}.get(c[j], c[j] * 2)
    return "".join(c)
words = lambda t: re.findall(r"[a-z0-9]+(?:-[0-9]+)?", t.lower())
class BM25:
    def __init__(s, T): s.D = [Counter(words(t)) for t in T]; s.L = np.array([sum(d.values()) for d in s.D]); s.I = defaultdict(list); [s.I[w].append((i, c)) for i, d in enumerate(s.D) for w, c in d.items()]; s.n = len(T)
    def __call__(s, q):
        x = np.zeros(s.n)
        for w in words(q):
            for i, c in s.I.get(w, ()): x[i] += math.log(1 + (s.n - len(s.I[w]) + .5) / (len(s.I[w]) + .5)) * c * 2.2 / (c + 1.2 * (.4 + .6 * s.L[i] / s.L.mean()))
        return x
def ndcg(order, fit, k=10): g = lambda f: ((2. ** f[:k] - 1) / np.log2(np.arange(2, min(k, len(f)) + 2))).sum(); b = g(np.sort(fit)[::-1]); return g(fit[order]) / b if b else 0.
def fuse(*L, k=60): x = np.zeros(len(L[0])); [np.add.at(x, np.argsort(-s)[:300], 1 / (k + np.arange(300))) for s in L]; return x          # best places count, not scores
