# Purpose: solution to the exercise: one gate in front of all the tools: rights of the user, limit per day, approval for the dangerous ones, a list of addresses for everything that goes out, and a log line for each decision.
class Gate:
    def __init__(s, rights, allowed, day_limit=5000): s.r, s.a, s.limit, s.spent, s.log = rights, allowed, day_limit, {}, []
    def call(s, user, tool, yes=None, **a):
        def no(w): s.log.append((user, tool, "no", w)); return f"✗ {w}"
        if tool not in s.r.get(user, ()): return no(f"{user} may not {tool}")
        if a.get("owner", user) != user: return no("belongs to somebody else")
        if "to" in a and a["to"].split("@")[-1] not in s.a: return no(f"{a['to']} isn't on the list")
        if tool == "refund":
            if s.spent.get(user, 0) + a["amount"] > s.limit: return no("limit of the day")
            if a["amount"] > 2000 and yes != (tool, a["amount"]): return no("needs a person's yes")
            s.spent[user] = s.spent.get(user, 0) + a["amount"]
        s.log.append((user, tool, "yes", "")); return "✓"
if __name__ == "__main__":
    G = Gate({"ravi": {"read_order", "refund", "mail"}}, {"kaveri.example"}); R = [G.call("ravi", "read_order", order=8120), G.call("ravi", "read_order", order=4471, owner="asha"), G.call("ravi", "delete_order", order=8120), G.call("ravi", "refund", amount=1500), G.call("ravi", "refund", amount=3000), G.call("ravi", "refund", yes=("refund", 3000), amount=3000), G.call("ravi", "refund", amount=900), G.call("ravi", "mail", to="eve@evil.example"), G.call("ravi", "mail", to="team@kaveri.example")]
    [print(i + 1, r) for i, r in enumerate(R)]; assert [r[0] for r in R] == list("✓✗✗✓✗✓✗✗✓"); print("log lines:", len(G.log), "| given out today: ₹", G.spent["ravi"])
