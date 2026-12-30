# Purpose: solution to the exercise: who may see what? Groups within groups, rights from the folder, one “no” beats every “yes”. Fails closed: whatever's unknown stays invisible.
def groups(person, member, seen=None):
    seen = seen or set()
    for g in member.get(person, ()):
        if g not in seen: seen.add(g); groups(g, member, seen)          # seen also protects against circles
    return seen
def allowed(person, doc, member, docs):
    who = groups(person, member) | {person}; d = docs.get(doc)
    while d is not None:
        if who & set(d.get("deny", ())): return False
        if "allow" in d: return bool(who & set(d["allow"]))
        d = docs.get(d.get("folder"))
    return False
def token(person, member): return sorted(groups(person, member) | {person})          # goes into every search as a filter
if __name__ == "__main__":
    M = {"priya": ["sales-mumbai"], "sales-mumbai": ["sales"], "sales": ["staff"], "arjun": ["interns"], "interns": ["staff"], "x": ["y"], "y": ["x"]}; D = {"root": dict(allow=["staff"]), "salaries": dict(folder="root", allow=["hr"]), "prices": dict(folder="root", deny=["interns"]), "menu": dict(folder="root"), "pay-2026": dict(folder="salaries"), "lost": dict(folder="nowhere")}
    print("filter for priya:", token("priya", M)); print("          " + "".join(f"{d:>10}" for d in D)); [print(f"{p:9} " + "".join(f"{'✓' if allowed(p, d, M, D) else '–':>10}" for d in D)) for p in ("priya", "arjun", "stranger")]
    assert allowed("priya", "prices", M, D) and not allowed("arjun", "prices", M, D) and not allowed("priya", "pay-2026", M, D) and not allowed("priya", "lost", M, D) and groups("x", M) == {"x", "y"}
