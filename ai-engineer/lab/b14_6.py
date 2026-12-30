# Purpose: step 6: a repeatable job packaged as a skill: a folder with SKILL.md (a short description that is always visible, the steps only when needed) and a script for the part a small model gets wrong: reading dates and counting days. Measured: what knowing five skills costs, whether the right one is chosen, and where the work should be done.
import json, os, re, subprocess, sys
from lab import ask, chat, llm
D = "/tmp/skills"
SKILL = '''---
name: return-window
description: Decide whether an item can still be sent back, from the delivery date and the kind of item. Use when a customer asks if it's too late to return something.
---
# Return window
1. Run `python3 scripts/window.py "<the customer's message>"`. Never count the days yourself.
2. If it prints "ask: …", ask the customer exactly that.
3. Otherwise answer in one sentence: yes or no, and the last day, as the script printed it.
4. If it's too late, mention the warranty (two years for appliances) instead of a return.
Rules: kitchen appliances 45 days, cookware and accessories 30 days, the day of delivery doesn't count.
'''
WINDOW = r'''import datetime as dt, re, sys
APPLIANCE, COOKWARE = ("mixer", "kettle", "fryer", "toaster", "iron", "cooker", "purifier"), ("pan", "pot", "knife", "tawa", "kadai", "lid")
text = sys.argv[1].lower(); M = "january february march april may june july august september october november december".split()
days = [dt.date(2026, M.index(m) + 1, int(d)) for d, m in re.findall(r"(\d{1,2})(?:st|nd|rd|th)? (" + "|".join(M) + ")", text)]
kind = "appliance" if any(w in text for w in APPLIANCE) else "cookware" if any(w in text for w in COOKWARE) else None
if len(days) != 2: print("ask: on which day was it delivered, and what's the date today?"); sys.exit()
if kind is None: print("ask: which item is it?"); sys.exit()
delivered, today = min(days), max(days); last = delivered + dt.timedelta(days=45 if kind == "appliance" else 30)
print(("yes" if today <= last else "no") + ", last day " + last.isoformat())
'''
OTHERS = {"track-parcel": "Find where a parcel is and when it arrives, from the order number.", "warranty-claim": "Start a repair under warranty: check the purchase date, the fault, and book a service centre.", "complaint-reply": "Write a friendly reply of at most 80 words to a complaint, after looking up the order.", "gift-card-balance": "Look up how much is left on a gift card and until when it's valid."}
def install():
    os.makedirs(f"{D}/return-window/scripts", exist_ok=True); open(f"{D}/return-window/SKILL.md", "w").write(SKILL); open(f"{D}/return-window/scripts/window.py", "w").write(WINDOW)
    for n, d in OTHERS.items(): os.makedirs(f"{D}/{n}", exist_ok=True); open(f"{D}/{n}/SKILL.md", "w").write(f"---\nname: {n}\ndescription: {d}\n---\n(steps)\n")
def catalogue(): return {m["name"]: m["description"] for f in sorted(os.listdir(D)) for m in [dict(re.findall(r"^(\w+): (.+)$", open(f"{D}/{f}/SKILL.md").read().split("---")[1], re.M))]}
n = lambda s: len(llm().tokenize(s.encode(), add_bos=False))
ASKS = [("I got my mixer on 3 June. Today is 10 July. Can I still return it?", "return-window", "yes, last day 2026-07-18"), ("Frying pan delivered on 1 June, today is 5 July: too late to send it back?", "return-window", "no, last day 2026-07-01"), ("Is it too late? Kettle came on 20 May, it's 2 July now.", "return-window", "yes, last day 2026-07-04"), ("Can I return the knife set? Delivered 1 June, today 15 July.", "return-window", "no, last day 2026-07-01"), ("Air fryer arrived 1 June, today is 20 July. Return possible?", "return-window", "no, last day 2026-07-16"), ("Delivered 10 June, a cooking pot. Today 9 July. Still returnable?", "return-window", "yes, last day 2026-07-10"),
        ("Where is my parcel? Order 1070.", "track-parcel", None), ("My mixer stopped working after 8 months.", "warranty-claim", None), ("The driver was rude, I want to complain.", "complaint-reply", None), ("How much is left on my gift card?", "gift-card-balance", None), ("Do you sell washing machines?", "none", None), ("What are your opening hours in Pune?", "none", None)]
def choose(cat, q): t = chat([{"role": "system", "content": "Skills you can use:\n" + "\n".join(f"- {k}: {v}" for k, v in cat.items()) + "\nWhich skill fits the customer's message? Reply with JSON {\"skill\": name or \"none\"}."}, {"role": "user", "content": q}], max_tokens=30, response_format={"type": "json_object", "schema": {"type": "object", "properties": {"skill": {"type": "string", "enum": [*cat, "none"]}}, "required": ["skill"]}}); return json.loads(t)["skill"]
def yes_no(a): y = re.match(r"\W*(yes|no)\b", a, re.I); return y.group(1).lower() if y else "?"
if __name__ == "__main__":
    install(); cat = catalogue(); print(f"always in the prompt: 5 descriptions = {n(chr(10).join(f'- {k}: {v}' for k, v in cat.items()))} pieces; loaded only when chosen: SKILL.md {n(SKILL)} pieces, the script is run, never read")
    got = [choose(cat, q) for q, want, _ in ASKS]; print(f"right skill chosen from the descriptions alone: {sum(g == w for g, (_, w, _) in zip(got, ASKS))} of 12")
    R = [(q, t) for q, w, t in ASKS if t]
    alone = [ask(f"{q}\nRules: kitchen appliances 45 days, cookware 30 days, the day of delivery doesn't count. Start your answer with yes or no.") for q, _ in R]
    words = [json.loads(chat([{"role": "system", "content": "Fill in the arguments: the delivery date and today's date as YYYY-MM-DD (the year is 2026), and the kind of item."}, {"role": "user", "content": q}], max_tokens=60, response_format={"type": "json_object", "schema": {"type": "object", "properties": {"delivered": {"type": "string"}, "kind": {"type": "string", "enum": ["appliance", "cookware"]}, "today": {"type": "string"}}, "required": ["delivered", "kind", "today"]}})) for q, _ in R]
    import datetime as dt
    def by_model(w):          # the model wrote the dates and the kind, a script only counts
        try: d, t = dt.date.fromisoformat(w["delivered"]), dt.date.fromisoformat(w["today"]); last = d + dt.timedelta(days=45 if w["kind"] == "appliance" else 30); return ("yes" if t <= last else "no") + ", last day " + last.isoformat()
        except ValueError: return "error: " + w["delivered"]
    mine = [by_model(w) for w in words]; script = [subprocess.run([sys.executable, f"{D}/return-window/scripts/window.py", q], capture_output=True, text=True).stdout.strip() for q, _ in R]
    print(f"\nsix return questions (3 yes, 3 no), right:\n   the model counts itself      {sum(yes_no(a) == t[:t.index(',')] for a, (_, t) in zip(alone, R))} of 6 (it said yes {sum(yes_no(a) == 'yes' for a in alone)} times)\n   the model writes the dates   {sum(m == t for m, (_, t) in zip(mine, R))} of 6\n   the script reads the message {sum(s == t for s, (_, t) in zip(script, R))} of 6")
    for (q, t), a, w, m in zip(R, alone, words, mine): print(f"   {q[:36]:36} truth {t.split(",")[0]:3} | alone {yes_no(a):3} | model wrote {w['delivered']}, {w['kind']}")
    print("\n" + subprocess.run([sys.executable, f"{D}/return-window/scripts/window.py", "My mixer is broken, can I return it?"], capture_output=True, text=True).stdout.strip())
