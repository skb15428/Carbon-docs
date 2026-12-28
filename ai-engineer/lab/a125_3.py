# Purpose: who may do what in a cloud? A small judge for permissions as AWS, Azure and Google have one: everything's forbidden, unless a rule allows it, and an explicit “no” beats every “yes”. What can a thief do with the rights of the chat program, wide and narrow? And how long does a stolen key live?
from fnmatch import fnmatch
def may(rules, action, thing, ctx=None):          # rules: (allow or deny, actions, things, conditions)
    hit = [e for e, a, t, c in rules if any(fnmatch(action, x) for x in a) and any(fnmatch(thing, x) for x in t) and all((ctx or {}).get(k) == v for k, v in c.items())]; return "deny" not in hit and "allow" in hit
WIDE = [("allow", ["*"], ["*"], {})]
NARROW = [("allow", ["model:invoke"], ["model/fast@*", "model/clever@*"], {}), ("allow", ["store:get"], ["docs/public/*"], {}), ("allow", ["db:read", "db:write"], ["table/message"], {}), ("deny", ["*"], ["docs/hr/*"], {}), ("deny", ["model:invoke"], ["*"], {"network": "internet"})]
TRY = [("model:invoke", "model/clever@2026-11", "inside"), ("model:invoke", "model/clever@2026-11", "internet"), ("model:invoke", "model/huge@1", "inside"), ("store:get", "docs/public/returns.pdf", "inside"), ("store:get", "docs/hr/salaries.xlsx", "inside"), ("store:delete", "docs/public/returns.pdf", "inside"), ("db:read", "table/payment", "inside"), ("role:create", "role/admin", "inside")]
if __name__ == "__main__":
    print("the chat program tries …                       | from     | wide “*” | narrow"); [print(f"{a:12} {t:33} | {n:8} | {'yes' if may(WIDE, a, t, dict(network=n)) else 'no':8} | {'yes' if may(NARROW, a, t, dict(network=n)) else 'no'}") for a, t, n in TRY]
    w = sum(may(WIDE, a, t, dict(network=n)) for a, t, n in TRY); k = sum(may(NARROW, a, t, dict(network=n)) for a, t, n in TRY); print(f"together: {w} of 8, {k} of 8 (and these two it needs)")
    print("\nstolen on a Monday, noticed after 9 days: how long can the thief use it?"); [print(f"  {n:45} {x}") for n, x in (("a key in a file, valid without limit", "9 days, until somebody changes it everywhere"), ("a key that's changed every 90 days", "9 days as well"), ("a role: the machine fetches a pass for 1 hour", "at most 1 hour"))]
