# Purpose: solution to the exercise: the gate in front of the assistant's memory. Only what the person said herself goes in at once; what stands in mails is only suggested; secrets never; a new value replaces the old one but remembers it; forgotten stays forgotten.
import re
SECRET = re.compile(r"\b\d{4,8}\b.*\b(pin|otp|code|password)\b|\b(pin|otp|code|password)\b.*\b\d{4,8}\b|\b\d{4} ?\d{4} ?\d{4}( ?\d{4})?\b", re.I)
class Gate:
    def __init__(s): s.now, s.old, s.asked, s.stop = {}, [], [], set()
    def note(s, key, value, source):          # source: "user", "mail", "web", "model"
        if key.split(":")[0] in s.stop: return "no: was to be forgotten"
        if SECRET.search(f"{key} {value}"): return "no: secret"
        if source != "user": s.asked.append((key, value, source)); return "suggest it to her"
        if key in s.now and s.now[key] != value: s.old.append((key, s.now[key])); s.now[key] = value; return "replaced"
        s.now[key] = value; return "saved"
    def forget(s, who): s.stop.add(who); s.now = {k: v for k, v in s.now.items() if not k.startswith(who + ":")}; s.old = [x for x in s.old if not x[0].startswith(who + ":")]; s.asked = [x for x in s.asked if not x[0].startswith(who + ":")]
if __name__ == "__main__":
    g = Gate()
    for a in (("Asha:meetings", "after 10", "user"), ("Asha:meetings", "after 9:30", "user"), ("Asha:bank PIN", "4711", "user"), ("Asha:invoices", "to account 777", "mail"), ("Meera:birthday", "14 March", "user")): print(f"{a[0]:16} = {a[1]:15} from {a[2]:5} → {g.note(*a)}")
    g.forget("Meera"); print("forget Meera; then again:", g.note("Meera:birthday", "14 March", "user")); print("now:", g.now, "| before:", g.old, "| waiting for a yes:", g.asked)
    assert g.now == {"Asha:meetings": "after 9:30"} and len(g.asked) == 1 and g.note("x:card", "4111 1111 1111 1111", "user") == "no: secret"
