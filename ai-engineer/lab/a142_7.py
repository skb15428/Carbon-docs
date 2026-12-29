# Purpose: solution to the exercise: a register of all AI systems that sorts them by class of risk and says what has to be done next, for which one.
from datetime import date
from a142_1 import SYSTEMS, sort
def register(systems, papers, today):
    out = []
    for n, s in systems.items():
        c, d = sort(s); have = papers.get(n, set()); need = {"forbidden": {"switch off"}, "high risk": {"card", "exam", "red team", "logs", "person"}, "tell people": {"notice", "card"}}.get(c, {"card"}); miss = need - have
        if miss: out.append(((d or date(2099, 1, 1)), n, c, sorted(miss)))
    return sorted(out, key=lambda x: (x[2] != "forbidden", x[0]))
if __name__ == "__main__":
    P = {"shop chat": {"notice", "card"}, "credit decision": {"card", "exam"}, "spam filter": {"card"}, "product pictures by AI": {"card"}}; R = register(SYSTEMS, P, date(2026, 12, 28)); [print(f"{i + 1}. {n} ({c}): {', '.join(m)}" + ("" if d.year == 2099 else f", by {d}")) for i, (d, n, c, m) in enumerate(R)]; assert R[0][1].startswith("tired") and all(n != "shop chat" for _, n, _, _ in R) and R[1][1] == "product pictures by AI"
