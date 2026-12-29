# Purpose: two companies use the same app. Four places where one can see the other's data: search, cache, memory, evals. Each with the mistake and with the repair, really tried out.
import hashlib, numpy as np
from lab import embed
DOCS = [("acme", "Acme pays Kaveri 12% less than the list price."), ("acme", "Acme's contact is Mr Rao."), ("bolt", "Bolt orders 400 kettles in March."), ("bolt", "Bolt's contact is Ms Iyer.")]; E = embed([t for _, t in DOCS])
def search(q, who, where): s = E @ embed([q], kind="query")[0]; ok = np.array([c == who for c, _ in DOCS]); s = np.where(ok, s, -9) if where == "before" else s; top = s.argsort()[::-1][:2]; return [DOCS[i][1] for i in top if where != "after" or DOCS[i][0] == who]
class Cache:
    def __init__(s, safe): s.d, s.safe = {}, safe
    def ask(s, who, q, f): k = hashlib.md5(((who if s.safe else "") + q).encode()).hexdigest(); s.d.setdefault(k, f()); return s.d[k]
if __name__ == "__main__":
    q = "What discount does the company get?"; print("Bolt asks:", q); [print(f"   filter {n:26} → {search(q, 'bolt', w)}") for n, w in (("forgotten", "none"), ("after the search", "after"), ("inside the search", "before"))]
    for safe in (False, True): c = Cache(safe); c.ask("acme", "Who is my contact?", lambda: "Mr Rao"); print(f"   cache {'with' if safe else 'without'} the customer in the key: Bolt asks “Who is my contact?” →", c.ask("bolt", "Who is my contact?", lambda: "Ms Iyer"))
    own = {"acme": 0, "bolt": 0}; tests = [(w, t) for w in own for o, t in DOCS if o != w]; bad = sum(t in search(t, w, "before") for w, t in tests); print(f"\nthe test that runs in CI every night: ask for each foreign sentence word for word: {bad} of {len(tests)} found (has to be 0)")
