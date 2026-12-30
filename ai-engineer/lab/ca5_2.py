# Purpose: the cursor is in the middle of the code. A model that only sees what's before it often guesses wrongly. Really tried with a small language model (0.6 billion weights): 80 places in library code that's newer than the model, complete to the end of the line. Then the text behind the cursor may help to choose.
import glob, json, os, random, numpy as np
from lab import DIR
def places(n=80, seed=2):
    import peft, trl; r = random.Random(seed); F = [f for p in (trl, peft) for f in sorted(glob.glob(os.path.dirname(p.__file__) + "/**/*.py", recursive=True)) if os.path.getsize(f) > 9000]; out = []
    while len(out) < n:
        t = open(r.choice(F), encoding="utf8").read(); i = r.randrange(3000, len(t) - 800); e = t.find("\n", i); rest = t[i:e]
        if 6 <= len(rest.strip()) <= 32 and not t[i - 1].isalnum() and "#" not in t[t.rfind("\n", 0, i):e] and '"""' not in t[i - 1200:e + 200]: out.append((t[i - 900:i], rest, t[e:e + 200]))
    return out
def run():
    from llama_cpp import Llama; m = Llama(f"{DIR}/qwen3-0.6b-q4.gguf", n_ctx=700, n_threads=2, logits_all=True, verbose=False); R = []
    def write(a, temp=0., seed=0): return m.create_completion(a, max_tokens=18, temperature=temp, seed=seed, stop=["\n"])["choices"][0]["text"]
    def fits(a, c, b):          # how expected is what stands behind the cursor, if this were the middle?
        x, y = m.tokenize((a[-400:] + c).encode()), m.tokenize(b.encode(), add_bos=False)[:24]; m.reset(); m.eval(x + y); z = np.array(m.scores[len(x) - 1:len(x) + len(y) - 1], dtype=np.float64); z -= np.log(np.exp(z - z.max(1, keepdims=True)).sum(1, keepdims=True)) + z.max(1, keepdims=True); return float(z[np.arange(len(y)), y].mean())
    for k, (a, mid, b) in enumerate(places()): c = list(dict.fromkeys([write(a)] + [write(a, .7, s) for s in range(5)])); R.append(dict(before=a[-60:], mid=mid, after=b[:60], c=c, f=[fits(a, x, b) for x in c]))
    return R
if __name__ == "__main__":
    p = f"{DIR}/cache/middle.json"
    if not os.path.exists(p): json.dump(run(), open(p, "w"))
    R = json.load(open(p)); ok = lambda x, r: x.strip() == r["mid"].strip(); w = lambda r: r["c"][int(np.argmax(r["f"]))]; n = len(R)
    print(f"{n} places, the rest of the line exactly right\n   only what's before the cursor:               {sum(ok(r['c'][0], r) for r in R) / n:.0%}\n   6 suggestions, chosen by what stands behind: {sum(ok(w(r), r) for r in R) / n:.0%}\n   one of the 6 was right:                      {sum(any(ok(x, r) for x in r['c']) for r in R) / n:.0%}")
    ex = [r for r in R if ok(w(r), r) and not ok(r["c"][0], r)][:1]; [print(f"\n…{r['before'][-45:]!r}\n   without: {r['c'][0]!r}\n   with:    {w(r)!r}\n   behind the cursor stands {r['after'][:45]!r}") for r in ex]
    print("\nhow a model learns it properly: <before> def area(r):\\n    return  <after> \\nprint(area(2))  <middle> 3.14 * r * r")
