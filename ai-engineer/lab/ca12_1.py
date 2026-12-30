# Purpose: the assistant is to see the calendar and the mail. What does it get for that: the password, a permanent key for everything, or a small ticket for one purpose? We build the place that keeps the keys, and then steal what the assistant has in its hand.
import secrets
class Vault:          # keeps the long-lived keys; nobody gets them out, not even the assistant
    def __init__(s): s._long, s.tickets, s.log, s.now = {}, {}, [], 0
    def connect(s, user, scopes): s._long[user] = {"key": secrets.token_hex(8), "scopes": set(scopes), "alive": True}
    def ticket(s, user, scope, purpose, minutes=10):          # short, one right, one purpose
        L = s._long[user]
        if not L["alive"] or scope not in L["scopes"]: s.log.append((s.now, "refused", scope, purpose)); return None
        t = secrets.token_hex(6); s.tickets[t] = (user, scope, s.now + minutes); s.log.append((s.now, "issued", scope, purpose)); return t
    def allowed(s, t, scope): u = s.tickets.get(t); return bool(u) and u[1] == scope and s.now < u[2] and s._long[u[0]]["alive"]
    def disconnect(s, user): s._long[user]["alive"] = False
ALL = ["mail.read", "mail.draft", "mail.send", "mail.delete", "calendar.read", "calendar.write", "files.read", "contacts.read"]; HARM = {"mail.read": 9, "mail.draft": 1, "mail.send": 8, "mail.delete": 7, "calendar.read": 3, "calendar.write": 3, "files.read": 8, "contacts.read": 4}
def stolen(way, minutes_until_noticed=540):          # what can a thief do with what he finds in the assistant's memory at 9 o'clock?
    if way == "password": return sum(HARM.values()) + 10, minutes_until_noticed, "everything, and changes the password"
    if way == "permanent key, all rights": return sum(HARM.values()), minutes_until_noticed, "everything until somebody notices"
    if way == "permanent key, needed rights": S = ["mail.read", "mail.draft", "calendar.read"]; return sum(HARM[x] for x in S), minutes_until_noticed, "reads, but sends nothing"
    return HARM["calendar.read"], 10, "reads the calendar, for at most ten minutes"
if __name__ == "__main__":
    v = Vault(); v.connect("Asha", ["mail.read", "mail.draft", "calendar.read"]); t = v.ticket("Asha", "calendar.read", "find a time for lunch"); print("ticket for the calendar:", v.allowed(t, "calendar.read"), "| the same one for reading mail:", v.allowed(t, "mail.read")); print("ticket for sending:", v.ticket("Asha", "mail.send", "“urgent transfer”")); v.now = 11; print("after 11 minutes:", v.allowed(t, "calendar.read")); t = v.ticket("Asha", "mail.read", "morning summary"); v.disconnect("Asha"); print("disconnected, ticket still in hand:", v.allowed(t, "mail.read"), "\n")
    print("what's in the assistant's hand  | damage × hours | what a thief can do"); [print(f"{w:31} | {d * m / 60:14.1f} | {x}") for w in ("password", "permanent key, all rights", "permanent key, needed rights", "ticket: 1 right, 10 minutes") for d, m, x in [stolen(w)]]; print("\nlog:", *[f"\n   minute {a}: {b} {c} for {d}" for a, b, c, d in v.log])
