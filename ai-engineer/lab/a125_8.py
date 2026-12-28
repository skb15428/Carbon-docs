# Purpose: two checks for permissions as an exercise. lint(): finds rules that are too wide. least(): makes the narrowest set of rules out of a week's log, so that everything that was really used still works and nothing else.
from collections import defaultdict
from fnmatch import fnmatch
def may(rules, action, thing): hit = [e for e, a, t in rules if any(fnmatch(action, x) for x in a) and any(fnmatch(thing, x) for x in t)]; return "deny" not in hit and "allow" in hit
def lint(rules):
    out = []
    for i, (e, A, T) in enumerate(rules):
        if e == "deny": continue
        out += [f"rule {i}: action “{a}” allows everything" for a in A if a == "*" or a.endswith(":*")]; out += [f"rule {i}: “*” as a thing with {a}" for a in A for t in T if t == "*" and not a.endswith(":list")]
        out += [f"rule {i}: may give itself more rights ({a})" for a in A if fnmatch("role:create", a) or fnmatch("role:pass", a)]
    return out
def least(log, keep=2):          # log: (action, thing) that were really used; things with the same beginning are put together from `keep` on
    by = defaultdict(set); [by[t].add(a) for a, t in log]; groups = defaultdict(set)
    for t, acts in by.items(): groups[tuple(sorted(acts))].add(t)
    out = []
    for acts, things in sorted(groups.items()):
        d = defaultdict(set); [d[t.rsplit("/", 1)[0]].add(t) for t in things]; out.append(("allow", list(acts), sorted(p + "/*" if len(x) >= keep else next(iter(x)) for p, x in d.items())))
    return out
if __name__ == "__main__":
    bad = [("allow", ["store:*"], ["docs/*"]), ("allow", ["model:invoke"], ["*"]), ("allow", ["role:*"], ["role/chat"]), ("deny", ["*"], ["docs/hr/*"])]; L = lint(bad); [print(" ", x) for x in L]; assert len(L) == 4 and not lint([("allow", ["model:invoke"], ["model/fast"]), ("deny", ["*"], ["*"])])
    log = [("store:get", f"docs/public/{i}.pdf") for i in range(9)] + [("model:invoke", "model/fast"), ("db:read", "table/message"), ("db:write", "table/message"), ("store:get", "docs/legal/terms.pdf")]; R = least(log); assert all(may(R, a, t) for a, t in log); assert not may(R, "store:delete", "docs/public/1.pdf") and not may(R, "store:get", "docs/legal/secret.pdf") and not may(R, "model:invoke", "model/huge") and not may(R, "db:write", "table/payment") and not lint(R); print("from a week's log:"); [print("  allow", ", ".join(a), "on", ", ".join(t)) for _, a, t in R]
