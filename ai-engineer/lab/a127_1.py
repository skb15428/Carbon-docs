# Purpose: the ladder in one experiment. The same 40 messages, turned into tickets: a language model that's only told what to do, with examples in the prompt, with the most similar examples looked up, and a 270 times smaller model that was fine-tuned for three minutes. Who gets how many right?
import json, re, time
from lab import chat, embed
from tune import NEW, TEST, keep, make, score, tuned
RULE = "Turn the message into JSON with exactly these keys: name, city, item, order (a number), kind (broken, late, wrong or missing), wish (refund, replace or call). Answer only with the JSON."
def prompt(m, shots=()): return [dict(role="system", content=RULE)] + [x for q, a in shots for x in (dict(role="user", content=q), dict(role="assistant", content=a))] + [dict(role="user", content=m)]
def read(t): g = re.search(r"\{.*?\}", t, re.S); return json.loads(g[0]) if g else {}
def grade(answers, pairs):          # whole tickets right, share of the fields right
    ok = f = 0
    for w, (_, a) in zip(answers, pairs):
        t = json.loads(a)
        try: d = read(w)
        except ValueError: d = {}
        ok += d == t; f += sum(d.get(k) == v for k, v in t.items()) / len(t)
    return ok, f / len(pairs)
def ways(pairs):
    lib = make(200, 5); E = embed([m for m, _ in lib]); near = lambda m: [lib[i] for i in (E @ embed([m])[0]).argsort()[-3:]]; fixed = make(3, 77)
    return {"only told what to do": lambda: [chat(prompt(m), 90) for m, _ in pairs], "+ 3 fixed examples": lambda: [chat(prompt(m, fixed), 90) for m, _ in pairs], "+ 3 similar ones looked up": lambda: [chat(prompt(m, near(m)), 90) for m, _ in pairs], "2 million, fine-tuned": lambda: score(keep("full-800st", lambda: tuned(steps=800)), pairs)["out"]}
if __name__ == "__main__":
    for name, T in (("known ways of writing", TEST[:40]), ("new people, new ways of writing", NEW[:40])):
        print(f"\n{name:32}| tickets right | fields right | seconds each")
        for n, f in ways(T).items(): t = time.time(); A = f(); s = (time.time() - t) / 40; ok, fl = grade(A, T); print(f"{n:32}| {ok:7} of 40 | {fl:11.0%}  | {s:.2f}", flush=True)
