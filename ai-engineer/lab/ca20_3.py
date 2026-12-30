# Purpose: “which version was the good one yesterday?” Every run is a version that's never changed again, with a pointer to the one it came from. Doesn't that get huge? 5,000 saves of long prompts in which only a sentence changes each time. And what's in the link you send to a colleague?
import hashlib, json, random, zlib
h = lambda x: hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
class Store:
    def __init__(s): s.parts, s.versions, s.labels, s.rights = {}, {}, {}, {}
    def save(s, state, parent=None, who="asha"):          # every message, every document is a part of its own; the same part's only there once
        P = [h(m) for m in state["messages"]]; [s.parts.setdefault(k, zlib.compress(json.dumps(m, ensure_ascii=False).encode())) for k, m in zip(P, state["messages"])]
        v = dict(messages=P, model=state["model"], settings=state["settings"], parent=parent, who=who); k = h({x: v[x] for x in ("messages", "model", "settings")}); s.versions.setdefault(k, v); return k
    def load(s, k): v = s.versions[k]; return dict(messages=[json.loads(zlib.decompress(s.parts[p])) for p in v["messages"]], model=v["model"], settings=v["settings"])
    def size(s): return sum(map(len, s.parts.values())) + sum(len(json.dumps(v)) for v in s.versions.values())
    def diff(s, a, b): A, B = s.versions[a], s.versions[b]; return [f"message {i + 1}" for i, (x, y) in enumerate(zip(A["messages"], B["messages"])) if x != y] + [f"{k}: {A['settings'].get(k)} → {B['settings'].get(k)}" for k in {*A["settings"], *B["settings"]} if A["settings"].get(k) != B["settings"].get(k)] + ([f"model: {A['model']} → {B['model']}"] if A["model"] != B["model"] else [])
    def share(s, k, by, to, texts=False): t = h([k, by, to, len(s.rights)]); s.rights[t] = dict(version=k, to=to, texts=texts); return t          # a link: which version, for whom, with or without the pasted customer texts
    def open(s, t, who):
        r = s.rights.get(t)
        if not r or who not in r["to"]: return None
        L = s.load(r["version"]); L["messages"] = [m if r["texts"] or not m.get("pasted") else {**m, "text": "[customer text, not shared]"} for m in L["messages"]]; return L
if __name__ == "__main__":
    r = random.Random(0); W = "customer order kitchen warranty return polite short answer please never always table price mixer delivery".split(); say = lambda n: " ".join(r.choice(W) + str(r.randrange(50)) for _ in range(n)); S = Store(); whole = 0; last = {}
    state = [dict(model="fast", settings={"temperature": 1}, messages=[{"role": "system", "text": say(900)}, {"role": "user", "text": say(2500), "pasted": True}, {"role": "user", "text": say(30)}]) for _ in range(40)]          # 40 projects
    for i in range(5000):
        p = r.randrange(40); s = state[p]; k = r.random()
        if k < .55: s["messages"][2] = {"role": "user", "text": say(30)}
        elif k < .8: t = s["messages"][0]["text"].split(" "); t[r.randrange(900)] = say(1); s["messages"][0] = {"role": "system", "text": " ".join(t)}
        elif k < .9: s["settings"] = {"temperature": round(r.random(), 1)}
        else: s["model"] = r.choice(["fast", "clever", "open"])
        whole += len(json.dumps(s)); last[p] = (S.save(s, last.get(p, (None,))[0]), *last.get(p, ())[:1])
    print(f"5,000 saves: as complete copies {whole / 1e6:.0f} MB, in parts {S.size() / 1e6:.1f} MB ({whole / S.size():.0f} times less); {len(S.versions):,} different versions, {len(S.parts):,} parts")
    a, b = last[3][1], last[3][0]; print(f"\nproject 3, {a} → {b}: {S.diff(a, b)}"); t = S.share(b, "asha", ["ravi"]); print(f"link for Ravi: /s/{t}\n   Ravi sees:  {[m['text'][:28] + '…' for m in S.open(t, 'ravi')['messages']]}\n   Meera sees: {S.open(t, 'meera')}"); x = S.load(b); x["messages"][2] = {"role": "user", "text": "mine now"}; c = S.save(x, b, "ravi"); print(f"Ravi changes something → a version of his own, {c}, parent {S.versions[c]['parent']}; Asha's is untouched: {S.load(b)['messages'][2]['text'] != 'mine now'}")
