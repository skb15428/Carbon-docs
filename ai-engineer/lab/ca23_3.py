# Purpose: the company says “no card numbers to the outside”. The health team wants to be stricter, the shop wants an exception for its order numbers. Who may do what? Rules on three levels, and a test with thousands of random settings that nobody can ever become looser than the level above allows.
import random
ORDER = ["allow", "note", "mask", "ask", "block"]          # from loose to strict
COMPANY = {"card": ("mask", True), "health": ("mask", True), "phone": ("mask", False), "order number": ("mask", False), "swearing": ("note", False), "source code": ("ask", False)}          # (what happens, fixed?): fixed ones may only be made stricter below
def resolve(*levels):          # company, department, team → what holds, and who decided it
    out = {k: (a, "company", f) for k, (a, f) in levels[0].items()}; refused = []
    for name, L in zip(("department", "team"), levels[1:]):
        for k, (a, f) in L.items():
            old, who, fixed = out.get(k, ("allow", "nobody", False))
            if fixed and ORDER.index(a) < ORDER.index(old): refused.append(f"{name} wants “{a}” for {k}, but {who} has fixed “{old}”"); continue
            out[k] = (a, name, fixed or f)
    return out, refused
def apply(policy, found):          # found: kinds seen in a text → the strictest one counts
    A = [(policy.get(k, ("ask", "nobody has decided", False)), k) for k in found]; return max(A, key=lambda x: ORDER.index(x[0][0])) if A else (("allow", "-", False), "-")
if __name__ == "__main__":
    dep = {"phone": ("block", True)}; team = {"order number": ("allow", False), "health": ("allow", False), "phone": ("mask", False), "swearing": ("block", False)}; P, no = resolve(COMPANY, dep, team); print("what holds for this team:"); [print(f"   {k:13} {a:6} (decided by: {w})") for k, (a, w, _) in P.items()]; print("refused:", *no, sep="\n   ")
    for f in (["order number"], ["order number", "health"], ["passport"]): (a, who, _), k = apply(P, f); print(f"text with {', '.join(f)}: {a} because of {k}, {who}")
    r = random.Random(0); K = list(COMPANY); some = lambda: {k: (r.choice(ORDER), r.random() < .4) for k in r.sample(K, r.randrange(4))}
    for _ in range(20_000):
        a, b, c = {k: (r.choice(ORDER), r.random() < .5) for k in K}, some(), some(); Q, _ = resolve(a, b, c); assert all(ORDER.index(Q[k][0]) >= ORDER.index(v) for k, (v, f) in a.items() if f) and all(ORDER.index(Q[k][0]) >= ORDER.index(v) for k, (v, f) in b.items() if f and not (a[k][1] and ORDER.index(v) < ORDER.index(a[k][0])))
    print("\n20,000 random settings: a fixed rule was never made looser")
