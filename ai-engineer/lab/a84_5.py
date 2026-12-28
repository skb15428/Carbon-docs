# Purpose: does the assistant learn from corrections? 72 messages come in one after the other. If a person corrects one, message and right department are kept; for each new message the most similar earlier ones are put in as examples. No training, only a list.
import re, numpy as np
from inbox import DEP, MAIL, ask_dep, shares, sort
from lab import embed
V = embed([t for t, _ in MAIL], kind="passage"); N = len(MAIL)
def stream(way, k=4, seed=0):
    seen, right, conf, human = [], [], [], 0
    for i, (t, dep) in enumerate(MAIL):
        ex = [MAIL[j] for j in sorted(seen, key=lambda j: -V[j] @ V[i])[:k]][::-1] if way != "never" else []       # the most similar one last, right in front of the question
        a, p = sort(t, ex); right.append(a == dep); conf.append(p)
        if way == "every answer checked" or (way == "only mistakes kept" and a != dep): seen.append(i)
        if way == "asks when unsure" and p < .9: seen.append(i); human += 1                                          # only the unsure ones are seen by a person, and only those are learned from
    return np.array(right), np.array(conf), human, len(seen)
def votes(k=4):                                                              # without any language model: the most similar earlier messages vote (and learn from every answer)
    out = []
    for i, (t, dep) in enumerate(MAIL):
        v = {}; [v.__setitem__(MAIL[j][1], v.get(MAIL[j][1], 0) + float(V[j] @ V[i])) for j in sorted(range(i), key=lambda j: -V[j] @ V[i])[:k]]; out.append(max(v, key=v.get) == dep if v else False)
    return np.array(out)
RULES = "\n\nHouse rules, the first one that fits counts:\n1. The sender is a firm, hotel, school, office, clinic or restaurant: business.\n2. It's about a filter, jar, seal, blade, lid, basket or knob: spares.\n3. Otherwise: whatever the message is about."
def with_rules():                                                             # a person has read the corrections and written them down as two rules
    p = [shares(ask_dep(t).replace("\n\nMessage:", RULES + "\n\nMessage:"), list(DEP)) for t, _ in MAIL]; return np.array([list(DEP)[int(x.argmax())] == k for x, (_, k) in zip(p, MAIL)])
def in_code(k=4):                                                             # the same two rules as three lines of program; the model with examples only gets the rest, and only four departments to choose from
    seen, out = [], []
    for i, (t, dep) in enumerate(MAIL):
        a = "business" if re.search(r"\b(we're|we are|our (?!order)|firm|compan|hotel|school|office|clinic|restaurant|caf|hostel)", t, re.I) or any(int(x) >= 10 for x in re.findall(r"\b\d+ (?=kettles|toasters|mixers|pans|cookers|filters|purifiers)", t)) else "spares" if re.search(r"filter|\bjar|seal|blade|\blid\b|basket|knob", t, re.I) else None
        if a is None: ex = [MAIL[j] for j in sorted(seen, key=lambda j: -V[j] @ V[i])[:k]][::-1]; left = [d for d in DEP if d not in ("business", "spares")]; p = shares(ask_dep(t, ex), left); a = left[int(p.argmax())]; seen.append(i)
        out.append(a == dep)
    return np.array(out)
if __name__ == "__main__":
    print(f"{'':26} messages 1–24 | 25–48 | 49–72 | together | kept examples")
    for w in ("never", "only mistakes kept", "every answer checked"): r, c, _, n = stream(w); print(f"{w:26} {r[:24].mean():10.0%}    | {r[24:48].mean():5.0%} | {r[48:].mean():5.0%} | {r.mean():7.0%}  | {n:4}")
    r = votes(); print(f"{'no model, neighbours vote':26} {r[:24].mean():10.0%}    | {r[24:48].mean():5.0%} | {r[48:].mean():5.0%} | {r.mean():7.0%}  | {N:4}")
    r = with_rules(); print(f"{'two rules in the prompt':26} {r[:24].mean():10.0%}    | {r[24:48].mean():5.0%} | {r[48:].mean():5.0%} | {r.mean():7.0%}  |  – ")
    r = in_code(); print(f"{'the rules as program':26} {r[:24].mean():10.0%}    | {r[24:48].mean():5.0%} | {r[48:].mean():5.0%} | {r.mean():7.0%}  |  – ")
    r, c, h, n = stream("asks when unsure"); auto = c >= .9; print(f"\nasks when it's less than 90% sure: {h} of {N} to a person ({(~auto[:24]).sum()} of the first 24, {(~auto[48:]).sum()} of the last 24); by itself {auto.sum()}, of these wrong {(~r[auto]).sum()}")
    E2 = [MAIL[j] for j in range(48)]; print("\ntwo house rules nobody told it:"); 
    for t in ("How much is a seal for the pressure cooker?", "Our school needs an invoice for 15 kettles."): v = embed([t], kind="passage")[0]; ex = [E2[j] for j in np.argsort(-(V[:48] @ v))[:4]][::-1]; print(f"  “{t}”  without: {sort(t)[0]}, with 4 earlier cases: {sort(t, ex)[0]}")
