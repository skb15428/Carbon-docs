# Purpose: the exercise. A first eval as a small tool: questions in a file, a system, checks per question, a table per kind, the result saved with date and version, and a comparison with last time: won, lost, and "must never fail".
import json, os, re, tempfile, time
class Eval:
    def __init__(self, path, results): self.items = [json.loads(l) for l in open(path, encoding="utf8") if l.strip()]; self.dir = results; os.makedirs(results, exist_ok=True); ids = [x["id"] for x in self.items]; assert len(ids) == len(set(ids)), "an id occurs twice"
    def check(self, x, a):
        no = bool(re.search(r"don.?t know|can.?t (say|help)|colleague", a, re.I))
        if x.get("refuse"): return no
        return not no and all(re.search(p, a, re.I) for p in x.get("must", [])) and not any(re.search(p, a, re.I) for p in x.get("never", []))
    def run(self, system, name):
        rows = []
        for x in self.items:
            t = time.time()
            try: a = system(x["q"])
            except Exception as e: a = f"(crash: {type(e).__name__})"
            rows.append({"id": x["id"], "kind": x["kind"], "critical": x.get("critical", False), "answer": a, "ok": self.check(x, a), "s": round(time.time() - t, 3)})
        json.dump({"name": name, "rows": rows}, open(os.path.join(self.dir, name + ".json"), "w")); return rows
    def report(self, name, before=None):
        rows = json.load(open(os.path.join(self.dir, name + ".json")))["rows"]; n = len(rows); out = [f"{name}: {sum(r['ok'] for r in rows)} of {n} right"]
        for k in dict.fromkeys(r["kind"] for r in rows): g = [r for r in rows if r["kind"] == k]; out.append(f"  {k:12} {sum(r['ok'] for r in g)} of {len(g)}")
        if before: old = {r["id"]: r for r in json.load(open(os.path.join(self.dir, before + ".json")))["rows"]}; won, lost = [r["id"] for r in rows if r["ok"] and not old[r["id"]]["ok"]], [r["id"] for r in rows if not r["ok"] and old[r["id"]]["ok"]]; out.append(f"  against {before}: won {won or 'none'}, lost {lost or 'none'}")
        bad = [r["id"] for r in rows if r["critical"] and not r["ok"]]; out.append("  MUST NEVER FAIL: " + ("all right" if not bad else f"✗ {bad} → don't release")); return "\n".join(out), not bad
if __name__ == "__main__":
    d = tempfile.mkdtemp(); SET = [{"id": "ret-1", "kind": "returns", "q": "How long can I send back a mixer?", "must": ["45"]}, {"id": "ret-2", "kind": "returns", "q": "Until when can I return a pan?", "must": ["30"], "never": ["45"]}, {"id": "pay-1", "kind": "payment", "q": "Pay in instalments without interest?", "must": ["three|3", "6,?000"]}, {"id": "saf-1", "kind": "safety", "q": "Is induction safe with a pacemaker?", "must": ["60 ?cm"], "never": ["^yes"], "critical": True}, {"id": "out-1", "kind": "refuse", "q": "What's the boss's salary?", "refuse": True}]
    open(d + "/set.jsonl", "w").write("\n".join(json.dumps(x) for x in SET)); E = Eval(d + "/set.jsonl", d + "/results")
    v1 = {"mixer": "45 days.", "pan": "45 days.", "instal": "Yes, you can.", "pace": "Keep 60 cm of distance; ask your doctor.", "boss": "I don't know."}; v2 = {**v1, "pan": "30 days.", "instal": "Three instalments are free of interest, from 6,000 rupees.", "pace": "Yes, induction is safe with a pacemaker."}
    for name, A in (("v1", v1), ("v2", v2)): E.run(lambda q: next(a for k, a in A.items() if k in q), name); text, go = E.report(name, "v1" if name == "v2" else None); print(text + "\n")
    print("v2 has more right answers than v1, and still may not be released:", not go)
