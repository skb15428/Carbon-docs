# Purpose: the same model that's wrong in 6 of 100 cases, in four roles. What an error costs depends on who notices it before it does harm. The sum says how much it may do on its own.
ERR = .06
ROLES = {"looks things up for the desk": dict(seen=.97, harm=40, check=.5, gain=9), "writes drafts, a person sends them": dict(seen=.90, harm=300, check=1.0, gain=14), "answers customers directly": dict(seen=.25, harm=300, check=0, gain=22), "makes refunds itself": dict(seen=.05, harm=2400, check=0, gain=30)}          # share of errors that somebody notices in time; ₹ per one that gets through; ₹ for a person looking (per case); ₹ saved per case
def per_case(r, err=ERR): return r["gain"] - r["check"] * 5 - err * (1 - r["seen"]) * r["harm"]
def may_be_wrong(r): return (r["gain"] - r["check"] * 5) / ((1 - r["seen"]) * r["harm"])          # up to which error rate is it still worth it?
if __name__ == "__main__":
    print("role                               | errors that get through | ₹ per 1,000 cases | worth it up to an error rate of"); [print(f"{n:34} | {ERR * (1 - r['seen']):23.1%} | {per_case(r) * 1000:17,.0f} | {min(1, may_be_wrong(r)):.1%}") for n, r in ROLES.items()]
    print("\nthe same model: a help in one role, a loss in another. So first the role, then the model. And the refunds? With a limit of ₹500 the harm falls to a fifth:", end=" "); r = dict(ROLES["makes refunds itself"], harm=480); print(f"₹{per_case(r) * 1000:,.0f} per 1,000")
