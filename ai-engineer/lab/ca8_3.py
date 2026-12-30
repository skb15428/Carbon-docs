# Purpose: who works out the amount? Three steps of arithmetic with the rules in plain sight. Once by a (small) language model that has the rules in its prompt, once by ten lines of code to which the model only supplies the fields. 24 claims.
import re, numpy as np
from lab import ask
WEAR = {"plastic": 30, "glass": 0}; metal = lambda age: min(40, [0, 5, 10, 15, 25, 35, 40][min(age, 6)])
def pay(items, age, share=1000, insured=400_000):          # the rules, as code: tested, versioned, the same every time
    lines = [(n, kind, p, p * (100 - (metal(age) if kind == "metal" else WEAR[kind])) // 100) for n, kind, p in items]; return max(0, min(insured, sum(l[3] for l in lines) - share)), lines
RULES = "Rules: plastic parts: deduct 30%. Glass: deduct nothing. Metal parts: deduct {m}% (vehicle is {a} years old). Then subtract the own share of 1000 rupees from the sum."
def by_model(items, age): t = ask(RULES.format(m=metal(age), a=age) + "\nParts: " + ", ".join(f"{n} ({k}) {p} rupees" for n, k, p in items) + ".\nWork it out step by step, then write the last line as: PAYMENT: <number>", max_tokens=420); n = re.findall(r"PAYMENT\W*([\d,\.]+)", t); return int(float(n[-1].replace(",", "").rstrip(".") or 0)) if n else None
if __name__ == "__main__":
    r = np.random.default_rng(5); PARTS = [("bumper", "plastic"), ("windscreen", "glass"), ("door", "metal"), ("bonnet", "metal"), ("mirror", "glass"), ("grille", "plastic")]; R = []
    for _ in range(24): it = [(*PARTS[i], int(r.integers(10, 150)) * 100) for i in r.choice(6, r.integers(1, 4), replace=False)]; age = int(r.integers(0, 6)); R.append((it, age, pay(it, age)[0], by_model(it, age)))
    for k in (1, 2, 3): S = [x for x in R if len(x[0]) == k]; print(f"{k} part{'s' if k > 1 else ' '}: model right in {sum(a == b for *_, a, b in S)} of {len(S)}, code in {len(S)} of {len(S)}")
    bad = [(a, b) for *_, a, b in R if b is not None and a != b]; print(f"\nwhere the model was wrong: {np.median([abs(a - b) for a, b in bad]):,.0f} rupees off in the middle, at most {max(abs(a - b) for a, b in bad):,}; no number at all: {sum(b is None for *_, b in R)}"); it, age, a, b = next(x for x in R if x[3] is not None and x[2] != x[3]); print("example:", it, f"age {age} → right {a:,}, model {b:,}\n"); s, L = pay(it, age); print("as code, every line can be explained:"); [print(f"   {n:11} {k:8} {p:7,} → {q:7,}") for n, k, p, q in L]; print(f"   own share −1,000 → {s:,}")
