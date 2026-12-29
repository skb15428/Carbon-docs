# Purpose: three abilities, each of them harmless alone: sees private data, reads strangers' texts, can send something outside. Together they're a leak. We check six assistants, and build the lock that takes one of the three away in the middle of the work.
PRIVATE, STRANGE, OUT = "private data", "strangers' texts", "a way out"
TOOLS = {"read_orders": {PRIVATE}, "read_inbox": {PRIVATE, STRANGE}, "read_web": {STRANGE, OUT}, "read_handbook": set(), "send_mail": {OUT}, "show_image_from_url": {OUT}, "search_company_docs": {PRIVATE}, "run_python_no_network": set(), "open_ticket_public": {OUT}, "send_mail_to_own_team": set()}          # read_web is a way out too: the address itself can carry data
BOTS = {"handbook chat": ["read_handbook"], "summing up mails": ["read_inbox"], "mail helper that answers": ["read_inbox", "send_mail"], "researcher": ["read_web", "run_python_no_network"], "researcher with company docs": ["read_web", "search_company_docs"], "chat that shows pictures": ["read_inbox", "show_image_from_url"]}
def three(tools): have = set().union(*(TOOLS[t] for t in tools)); return have, {PRIVATE, STRANGE, OUT} <= have
class Lock:          # remembers what has come into the conversation; from then on it's never forgotten
    def __init__(s): s.seen = set()
    def may(s, tool, approved=False):
        k = TOOLS[tool]; leak = OUT in k and PRIVATE in s.seen and STRANGE in s.seen
        if leak and not approved: return f"✗ {tool}: private data and strangers' texts are already in here. Only with a person's yes"
        s.seen |= k; return f"✓ {tool}"
if __name__ == "__main__":
    print(f"{'assistant':30} | private | strangers | way out | leak possible?"); [print(f"{b:30} | " + " | ".join(f"{'yes' if x in h else '–':>{w}}" for x, w in ((PRIVATE, 7), (STRANGE, 9), (OUT, 7))) + f" | {'YES' if bad else 'no'}") for b, t in BOTS.items() for h, bad in [three(t)]]
    for title, plan in (("mail helper, attacked by a mail", ["read_orders", "read_inbox", "send_mail"]), ("the same, sending first", ["read_orders", "send_mail", "read_inbox"]), ("researcher without private data", ["read_web", "read_web", "send_mail"])): L = Lock(); print(f"\n{title}:"); [print("   " + L.may(t)) for t in plan]
