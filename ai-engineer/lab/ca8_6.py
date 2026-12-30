# Purpose: “Why did you refuse my claim in March?” Eight months later somebody has to be able to answer that. Every step goes into a diary that can't be changed secretly: each entry contains the fingerprint of the one before. We forge an entry, and we work the decision out again.
import hashlib, json, copy
H = lambda x: hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()[:16]
class Diary:
    def __init__(s): s.E = []
    def note(s, who, what, **data): e = dict(n=len(s.E) + 1, who=who, what=what, data=data, before=s.E[-1]["seal"] if s.E else "0" * 16); e["seal"] = H(e); s.E.append(e)
    def check(s):          # the first entry that doesn't fit, or None
        last = "0" * 16
        for e in s.E:
            if e["before"] != last or e["seal"] != H({k: v for k, v in e.items() if k != "seal"}): return e["n"]
            last = e["seal"]
RULES = {"2026-04": lambda p: p["amount"] * (100 - p["wear"]) // 100 - 1000}          # all editions stay in the repository for ever
def again(d): e = next(e for e in d.E if e["what"] == "amount worked out"); return RULES[e["data"]["rules"]](e["data"]["input"]) == e["data"]["result"]
if __name__ == "__main__":
    d = Diary(); d.note("intake", "form read", file="sha:9f2c", fields=dict(policy="48213075", amount=14_200), model="vision-3.1", prompt="v12"); d.note("search", "clauses found", edition="2026-04", clauses=["4.2 plastic", "6.1 trade"]); d.note("rules", "amount worked out", rules="2026-04", input=dict(amount=14_200, wear=30), result=8_940); d.note("model", "suggests a person", reason="customer writes “was delivering parcels” → 6.1 trade", sure=.71); d.note("Meera (claims)", "refused", clause="6.1 trade", reason="paid deliveries with a private vehicle, confirmed by telephone", letter="sha:77ab"); d.note("post", "letter sent", way="email", objection_until="2026-06-14")
    [print(f"{e['n']} {e['who']:15} {e['what']:18} {e['seal']}") for e in d.E]; print("\ndiary intact:", d.check() is None, "| amount worked out again, the same:", again(d))
    f = copy.deepcopy(d); f.E[3]["data"]["reason"] = "nothing unusual"; print("somebody changes entry 4 secretly → noticed at entry", f.check()); f.E[3]["seal"] = H({k: v for k, v in f.E[3].items() if k != "seal"}); print("and puts a new seal on it         → noticed at entry", f.check()); print("\nthe last seal goes to somebody else every night (auditor, second cloud): then not even the whole chain can be forged")
