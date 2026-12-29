# Purpose: a yes only counts for what was shown. What happens if the amount is changed between showing and doing, if the same yes is used twice, and how many approvals a day can a person really read?
import hashlib, json, numpy as np
def finger(a): return hashlib.sha256(json.dumps(a, sort_keys=True).encode()).hexdigest()[:12]
class Desk:
    def __init__(s): s.yes, s.done = {}, []
    def approve(s, action): s.yes[finger(action)] = True; return finger(action)          # the yes belongs to exactly this action
    def do(s, action): f = finger(action); ok = s.yes.pop(f, False); s.done += [action] if ok else []; return "done" if ok else "✗ nobody has approved this"
def risk(a): return ("free" if a["tool"] in ("read_order", "send_template") else "yes" if a["tool"] == "refund" and a["amount"] <= 2000 and a["to"] == "original payment" else "person")
if __name__ == "__main__":
    D = Desk(); a = dict(tool="refund", order=4471, amount=1900, to="account of the customer"); D.approve(a); print("changed afterwards to 19,000:", D.do(dict(a, amount=19000))); print("exactly as approved        :", D.do(a)); print("the same yes once more     :", D.do(a))
    r = np.random.default_rng(0); n = 1000; T = r.choice(["read_order", "send_template", "refund"], n, p=[.7, .22, .08]); A = [dict(tool=t, amount=int(r.lognormal(6.6, .8)), to="original payment" if r.random() < .93 else "another account") for t in T]; c = {k: sum(risk(x) == k for x in A) for k in ("free", "yes", "person")}
    print(f"\n1,000 actions a day: {c['free']} without asking, {c['yes']} small refunds to the original payment: automatic with a daily limit, {c['person']} to a person\nif a person had to approve all 1,000: 20 seconds each = {1000 * 20 / 3600:.1f} hours; after the 50th everybody just clicks yes"); bad = sum(x["to"] == "another account" for x in A if x["tool"] == "refund"); print(f"refunds to another account: {bad}, all of them are among the {c['person']}: {all(risk(x) == 'person' for x in A if x['tool'] == 'refund' and x['to'] == 'another account')}")
