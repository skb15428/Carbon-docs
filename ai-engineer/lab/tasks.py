# tasks.py: 120 small sums from the shop, from one step to four, and two ways to solve them with the same tiny model: a few short lines (about 110 tokens) or after long thinking (about 450). Stand for a cheap and a dear model. Used by page 120; every answer is kept on disk.
import hashlib, json, os, re, numpy as np
from lab import DIR, chat, llm
def make(n=120, seed=0):
    r = np.random.default_rng(seed); X = []; R = lambda a, b, s=1: int(r.integers(a, b)) * s; who = ["Asha", "Ravi", "Meera", "Imran"]; ware = ["kettle", "pan", "mixer", "toaster", "lamp"]
    for i in range(n):
        lv = i % 4 + 1; w, g = who[r.integers(4)], ware[r.integers(5)]
        if lv == 1: a, b = R(12, 90, 10), R(3, 50, 10); q, z = (f"A {g} costs {a} rupees and delivery costs {b} rupees. What does {w} pay altogether?", a + b) if i % 8 < 4 else (f"{w} has {a + b} rupees and buys a {g} for {b} rupees. How many rupees are left?", a)
        elif lv == 2: a, k, b = R(11, 60, 10), R(3, 9), R(2, 9, 10); q, z = f"{w} buys {k} pieces of the {g} for {a} rupees each and pays {b} rupees for delivery. What is the total?", k * a + b
        elif lv == 3: a, k, p = R(2, 20, 100), R(2, 7), R(1, 5, 10); q, z = f"A {g} costs {a} rupees. {w} buys {k} of them and gets {p}% off the total. What does {w} pay?", k * a * (100 - p) // 100
        else: a, k, p, b, m = R(2, 12, 100), R(3, 8), R(1, 4, 10), R(4, 9, 10), R(1, 3); q, z = f"{w} orders {k} pieces of the {g} for {a} rupees each. {m} of them {'is' if m == 1 else 'are'} sent back and refunded. On the rest there is {p}% off, and delivery costs {b} rupees. What does {w} pay in the end?", (k - m) * a * (100 - p) // 100 + b
        X.append(dict(id=i, level=lv, q=q, want=z))
    return X
def number(t): m = re.findall(r"-?\d[\d,]*(?:\.\d+)?", t.split("</think>")[-1]); return float(m[-1].replace(",", "")) if m else None
BRIEF, LONG = "\nCalculate step by step in short lines.", " Think step by step, then give the number."
def tokens(t): return len(llm().tokenize(t.encode(), add_bos=False))
def _keep(name, f):
    p = f"{DIR}/cache/task-{hashlib.md5(name.encode()).hexdigest()}.json"
    if not os.path.exists(p): json.dump(f(), open(p, "w"))
    return json.load(open(p))
def go(x, temp=0., seed=0, k=260):          # without thinking beforehand, only a few written steps; plus how sure it was: the lowest probability among all the digits it wrote
    m = llm(); r = np.random.default_rng(seed); ids = m.tokenize(f"<|im_start|>user\n{x['q']}{BRIEF} /no_think<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n".encode(), special=True); m.reset(); m.eval(ids); out, low = [], 1.
    for n in range(k):
        z = np.ctypeslib.as_array(m._ctx.get_logits(), shape=(m.n_vocab(),)).astype(float); p = np.exp((z - z.max()) / (temp or 1.)); p /= p.sum(); t = int(r.choice(len(p), p=p)) if temp else int(p.argmax())
        if t == m.token_eos(): break
        low = min(low, float(p[t])) if m.detokenize([t]).strip().isdigit() else low; out.append(t); m.eval([t])
    return dict(text=m.detokenize(out).decode(errors="ignore"), sure=low, n=len(out))
def cheap(x): d = _keep("cheap" + x["q"], lambda: go(x)); return dict(d, ok=number(d["text"]) == x["want"])
def dear(x): d = _keep("dear" + x["q"], lambda: (lambda t: dict(text=t, n=tokens(t)))(chat([dict(role="user", content=x["q"] + LONG)], max_tokens=1200, think=True))); return dict(d, ok=number(d["text"]) == x["want"])
def again(x, k=2): return _keep(f"again{k}" + x["q"], lambda: [go(x, .8, s + 1)["text"] for s in range(k)])          # twice more with chance
if __name__ == "__main__":
    import time; t = time.time()
    for f in (cheap, dear, again):
        for x in make(): f(x)
        print(f.__name__, round(time.time() - t), flush=True)
    for n, f in (("cheap", cheap), ("dear", dear)): D = [f(x) for x in make()]; print(n, [sum(d["ok"] for d, x in zip(D, make()) if x["level"] == l) for l in (1, 2, 3, 4)], "of 30 each,", round(sum(d["n"] for d in D) / len(D)), "tokens on average")
