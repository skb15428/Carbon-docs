# Purpose: who may read the notes? In the middle of the meeting it's about a dismissal, somebody comes ten minutes late, somebody says “off the record, please”. Rules in code, eight people who knock, and what they get to see.
from dataclasses import dataclass, field
@dataclass
class Meeting: turns: list; present: dict; private: list = field(default_factory=list); invited: set = field(default_factory=set); stopped: list = field(default_factory=list); level: str = "team"; shared: set = field(default_factory=set)          # turns: (minute, who, text); present: who → [(from, to)]; private: [(from, to, who may)]
def there(m, who, t): return any(a <= t <= b for a, b in m.present.get(who, []))
def view(m, who):          # the sentences this person may see
    out = []
    for t, w, x in m.turns:
        if any(a <= t <= b for a, b in m.stopped): continue          # “off the record”: was never written down
        box = next((ok for a, b, ok in m.private if a <= t <= b), None)
        if box is not None and who not in box: continue
        if m.level == "team" and (who in m.invited or who in m.shared): out.append(x)
        elif m.level == "present" and there(m, who, t): out.append(x)
    return out
if __name__ == "__main__":
    T = [(1, "Asha", "budget: six lakh"), (4, "Ravi", "supplier: Lotus Lights"), (9, "Asha", "Imran's contract is not extended"), (12, "Meera", "off the record: I am looking for something new"), (16, "Asha", "app starts on 2 April"), (20, "Ravi", "I'll test the payment")]
    m = Meeting(T, {"Asha": [(0, 25)], "Ravi": [(0, 25)], "Meera": [(0, 25)], "Leela": [(15, 25)]}, private=[(8, 10, {"Asha", "Meera"})], invited={"Asha", "Ravi", "Meera", "Leela", "Imran"}, stopped=[(11, 13)]); print(f"{len(T)} sentences. Everybody who was invited sees …"); [print(f"   {w:6} {len(view(m, w))}: {'; '.join(view(m, w)) or '–'}") for w in ("Asha", "Ravi", "Leela", "Imran", "Priya")]
    m.level = "present"; print("strict: only what was said while you were there"); [print(f"   {w:6} {len(view(m, w))}") for w in ("Asha", "Ravi", "Leela", "Imran")]; print("does the dismissal reach Imran, by notes or by search?", any("contract" in x for x in view(m, "Imran")), "| is “off the record” stored anywhere?", any("off the record" in x for w in m.present for x in view(m, w)))
