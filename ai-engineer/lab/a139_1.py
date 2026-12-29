# Purpose: which tools does the assistant really need? From a week's log we work out the smallest set of rights, and compare: what could an attacker do with the full set, what with the small one?
from collections import Counter
FULL = {"orders.read": 1, "orders.change": 3, "orders.delete": 5, "refund.up_to_2000": 3, "refund.any": 5, "customers.read_own": 1, "customers.read_all": 5, "customers.export": 5, "mail.send_template": 2, "mail.send_free": 4, "db.sql": 5}          # right → possible damage from 1 to 5
LOG = Counter({"orders.read": 8120, "customers.read_own": 7990, "mail.send_template": 2210, "refund.up_to_2000": 310, "orders.change": 145, "db.sql": 3, "refund.any": 1})          # what it used last week
NARROWER = {"db.sql": "orders.read", "refund.any": "refund.up_to_2000", "customers.read_all": "customers.read_own", "mail.send_free": "mail.send_template"}
def smallest(log, least=5): keep = {r for r, n in log.items() if n >= least}; rest = {r: n for r, n in log.items() if n < least}; return keep | {NARROWER[r] for r in rest if r in NARROWER}, rest
if __name__ == "__main__":
    S, rest = smallest(LOG); print(f"rights today: {len(FULL)}, used last week: {len(LOG)}, really needed: {len(S)}\n   kept: {', '.join(sorted(S))}\n   used {sum(rest.values())} times in a week: {dict(rest)} → by hand or by a person, not by the assistant")
    d = lambda R: sum(FULL[r] for r in R); print(f"\npossible damage (points): {d(FULL)} → {d(S)}; worst right: {max(FULL.values())} → {max(FULL[r] for r in S)}"); print(f"taken away without anybody noticing: {', '.join(sorted(set(FULL) - S - set(rest)))}")
