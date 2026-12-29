# Purpose: logs are the copy that everybody forgets. We write 300 conversations into a log, look for personal data in it, build a cloak in front of the log, and measure: what does it find, what does it miss, and can you still search for faults?
import random, re
from a138_3 import Cloak, FIND
r = random.Random(4); NAMES = ["Asha Kulkarni", "Ravi Menon", "Meera Shah", "Imran Khan", "Lena Paul"]
def conv(i): n = r.choice(NAMES); ph = f"{r.choice('6789')}{r.randint(1000, 9999)} {r.randint(10000, 99999)}"; mail = f"{n.split()[0].lower()}{i}@example.com"; t = r.choice([f"I'm {n}, call me on {ph}.", f"Send the invoice to {mail}, please. {n}", f"Order {r.randint(1000, 9999)} is missing. {ph}", "How do I clean the kettle?", f"write to me: {mail.replace('@', ' at ')}", f"my number is {' '.join(ph.replace(' ', ''))}"]); return dict(id=i, text=t, name=n, secrets=[s for s in (ph, mail) if s in t] + [n for _ in [0] if n in t] + ([mail] if " at " in t else []) + ([ph] if "number is" in t else []))
def leaks(rows, key): return sum(any(s in x[key] or s.replace("@", " at ") in x[key] or " ".join(s.replace(" ", "")) in x[key] for s in x["secrets"]) for x in rows)
def careful(t): t = re.sub(r"(\w+)\s+at\s+(\w+)\.(\w+)", r"\1@\2.\3", t); return re.sub(r"(?:\d ){9}\d", lambda g: g[0].replace(" ", ""), t)          # bring spelled-out forms into the usual form first
if __name__ == "__main__":
    R = [conv(i) for i in range(300)]; has = sum(bool(x["secrets"]) for x in R); print(f"300 log lines, {has} with personal data\n\nin front of the log           | lines that still give somebody away")
    for n, f in (("nothing", lambda x: x["text"]), ("patterns", lambda x: Cloak().hide(x["text"])), ("+ name from the customer record", lambda x: Cloak([x["name"]]).hide(x["text"])), ("+ spelled-out forms", lambda x: Cloak([x["name"]]).hide(careful(x["text"])))):
        for x in R: x["log"] = f(x)
        print(f"{n:29} | {leaks(R, 'log'):3} ({leaks(R, 'log') / has:.0%})")
    k = Cloak(["Asha Kulkarni"]); print("\nstill useful for finding faults:", k.hide("Asha Kulkarni, 98220 13579: order 4471 missing"), "→ order number and wording are still there"); print("rule: the cloak sits in the logging library, not in each program; raw text only for 7 days, separate, few readers")
