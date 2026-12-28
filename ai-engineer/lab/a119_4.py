# Purpose: whose answer is that? A cache that only looks at the question gives Ravi Asha's order, a customer the salary table of the staff, and everybody last month's price. What has to be in the key so that this can't happen?
import hashlib, json
K = lambda **k: hashlib.sha256(json.dumps(k, sort_keys=True).encode()).hexdigest()[:10]
DOCS = dict(prices=dict(v=7, group="all", text="The kettle costs 1,499 rupees."), salaries=dict(v=3, group="staff", text="Salary band 4: 9 to 14 lakh."))
ORDERS = dict(asha="KH-5531, a kettle, arrives tomorrow", ravi="KH-6120, a pan, was delivered on Monday")
def model(q, user, groups):          # stands for the whole chain: search with permissions, then answer
    if "my order" in q: return ORDERS[user], "personal"
    d = "salaries" if "salary" in q else "prices"; return (DOCS[d]["text"], d) if DOCS[d]["group"] in groups else ("I don't have anything on that.", d)
class Cache:
    def __init__(s, how): s.how, s.d, s.hits = how, {}, 0
    def key(s, q, user, groups):
        if s.how == "question": return K(q=q)
        personal = any(w in q for w in (" my ", " i ", " mine")); return K(q=q, user=user if personal else None, groups=sorted(groups), docs={n: d["v"] for n, d in DOCS.items() if d["group"] in groups}, prompt="v12", model="fast@2026-11", lang="en")
    def ask(s, q, user, groups):
        k = s.key(f" {q} ", user, groups)
        if k in s.d: s.hits += 1; return s.d[k], True
        s.d[k] = model(q, user, groups)[0]; return s.d[k], False
def day(C):
    out = []
    for q, u, g in (("where is my order", "asha", {"all"}), ("where is my order", "ravi", {"all"}), ("what is the salary for band 4", "mira", {"all", "staff"}), ("what is the salary for band 4", "ravi", {"all"}), ("what does the kettle cost", "asha", {"all"}), ("what does the kettle cost", "ravi", {"all"})): out.append((u, q, *C.ask(q, u, g)))
    DOCS["prices"].update(v=8, text="The kettle costs 1,299 rupees."); out.append(("asha", "what does the kettle cost (new price)", *C.ask("what does the kettle cost", "asha", {"all"}))); DOCS["prices"].update(v=7, text="The kettle costs 1,499 rupees."); return out
if __name__ == "__main__":
    for how, n in (("question", "key = only the question"), ("all", "key = question, person or groups, versions of the documents, prompt, model, language")): print(n); [print(f"  {u:5} {q:38} → {a}{'   (from the cache)' if h else ''}") for u, q, a, h in day(Cache(how))]
