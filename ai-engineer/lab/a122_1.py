# Purpose: which model is the cheapest? Per token the small one, by far. And per solved task, if a person has to do what it doesn't manage? Four ways for the same work: answering customer e-mails.
WAYS = {          # tokens in and out per attempt, ₹ per million, share solved, share of unsolved ones that nobody notices
    "small model": (2500, 250, 9, 45, .62, .10), "small, second try if a check fails": (2500, 250, 9, 45, .74, .08), "large model": (2500, 300, 80, 400, .88, .04), "large model that thinks": (2500, 2300, 80, 400, .92, .03)}
HUMAN, WRONG = 25., 60.          # ₹: a person does it (5 minutes), a wrong answer that nobody noticed (complaint, goodwill)
def cost(i, o, pi, po, ok, unseen, tries=1.): m = tries * (i * pi + o * po) / 1e6; bad = 1 - ok; return m, m + (bad - unseen) * HUMAN + unseen * WRONG
if __name__ == "__main__":
    print("way                                 | ₹ per million tokens | model ₹ per task | solved | everything ₹ per task")
    for n, (i, o, pi, po, ok, u) in WAYS.items(): a, b = cost(i, o, pi, po, ok, u, 1.38 if "second" in n else 1.); print(f"{n:35} | {pi:7} / {po:4}       | {a:16.3f} | {ok:6.0%} | {b:.2f}")
    print("\nfrom which cost of a person on is the large one worth it?"); a, b = [WAYS[k] for k in ("small model", "large model")]; d = (b[0] * b[2] + b[1] * b[3] - a[0] * a[2] - a[1] * a[3]) / 1e6; print(f"it costs ₹{d:.2f} more per task and solves {b[4] - a[4]:.0%} more: from ₹{d / (b[4] - a[4]):.2f} per case done by hand on")
