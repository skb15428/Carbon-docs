# Purpose: solution to the exercise: rough notes from a talk with a customer become half a page: what we understood, what's still open, what week 1 looks like. What nobody said is asked, not made up.
import re
NEED = {"problem": r"(takes?|lose|wait|looking)", "number today": r"\b\d+\s*(%|minutes|hours|mails|calls|questions)", "data": r"(sharepoint|excel|sap|pdf|export|database)", "who decides": r"(head of|director|decides|budget)", "what must never happen": r"(never|must not|not allowed)", "date": r"\b(january|february|march|april|may|june)\b"}
def scope(notes):
    lines = [l.strip("- ").strip() for l in notes.strip().splitlines() if l.strip()]; got = {k: next((l for l in lines if re.search(p, l, re.I)), None) for k, p in NEED.items()}; miss = [k for k, v in got.items() if not v]
    return dict(got={k: v for k, v in got.items() if v}, ask=miss, start="problem" not in miss and "data" not in miss and "number today" not in miss)
if __name__ == "__main__":
    s = scope("- agents take 9 minutes per mail, mostly looking for the right rule\n- about 400 mails a day\n- rules are in SharePoint and three PDFs, nobody knows which one counts\n- never promise a refund by itself\n- would be nice before the season"); [print(f"{k:24} {v}") for k, v in s["got"].items()]; print("still to ask:", ", ".join(s["ask"])); print("can we start in week 1?", "yes: 20 real mails, draft from the right rule, an agent checks" if s["start"] else "no")
    assert s["ask"] == ["who decides", "date"] and s["start"] and not scope("- we want AI")["start"]
