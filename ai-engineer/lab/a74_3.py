# Purpose: write, then criticise, then write again. The tiny model writes product texts for which five rules hold. Who criticises: nobody, the model itself, or a program that says exactly what's wrong? Counts texts without a mistake after each round.
import re
from lab import ask
from shop import P
BAD = r"best|perfect|amazing|ideal|great|revolution|ultimate"
def check(t, c):                                                              # the program as a critic: every rule with a clear message
    w = P[c][1].split(",")[0]; price = P[c][2]; n = len(t.split()); out = []
    if n > 25: out.append(f"it has {n} words, take out at least {n - 25}")
    if n < 18: out.append(f"it has {n} words, add at least {18 - n}, for example from the safety note")
    if "Kaveri Home" not in t: out.append("the name “Kaveri Home” is missing")
    if w.split()[0] not in t: out.append(f"“{w}” is missing")
    if price not in t: out.append(f"the price “{price} rupees” is missing")
    if m := re.search(BAD, t, re.I): out.append(f"the word “{m[0]}” is not allowed")
    return out
RULE = "Rules: 18 to 25 words. It contains the name Kaveri Home. It names the first technical value and the price in rupees. No advertising words such as best, perfect, amazing, ideal, great."
def write(c): return ask(f"Write one sentence for our shop about this product.\n{RULE}\n\n{P[c][0]} {c}: {P[c][1]}. Price {P[c][2]} rupees. Safety: {P[c][5]}", max_tokens=70).strip('" \n')
def again(t, c, critic, r): return ask(f"Product: {P[c][0]} {c}: {P[c][1]}. Price {P[c][2]} rupees. Safety: {P[c][5]}\n{RULE}\n\nYour text: {t}\n\nA colleague says: {critic}\n\nWrite the corrected text, one or two short sentences, nothing else.", max_tokens=70, temperature=.7, seed=r).strip('" \n')
def itself(t, c): return ask(f"{RULE}\n\nProduct: {P[c][0]} {c}: {P[c][1]}. Price {P[c][2]} rupees.\nText: {t}\n\nWhich rules does the text break? Answer in one sentence, or: none.", max_tokens=50)
first = {c: write(c) for c in P}; bad = [c for c in P if check(first[c], c)]; print(f"first draft: {len(P) - len(bad)} of {len(P)} without a mistake, {sum(len(check(first[c], c)) for c in P)} rules broken")
says = [itself(first[c], c) for c in bad]; print(f"asked for mistakes, the model finds none in {sum('not break' in x or 'none' in x.lower() or 'adheres' in x for x in says)} of these {len(bad)} texts\n\ncritic              right after round 1 … 6 | calls")
for name, critic in (("the model itself", itself), ("a program", lambda t, c: "; ".join(check(t, c)) or "none")):
    T, row, calls = dict(first), [], len(P)
    for r in range(6):
        for c in P:
            k = critic(T[c], c); calls += name[0] == "t"
            if not re.search(r"none|not break|adheres", k, re.I): new = again(T[c], c, k, r); calls += 1; T[c] = new if name[0] == "t" or len(check(new, c)) <= len(check(T[c], c)) else T[c]      # the program also keeps the better version
        row.append(sum(not check(t, c) for c, t in T.items()))
    print(f"{name:19} {'  '.join(f'{x:2}' for x in row)}   | {calls}")
c = bad[0]; print(f"\n{c}, first draft: {first[c]}\n  program: {'; '.join(check(first[c], c))}\n  model:   {itself(first[c], c)[:130]}\n  in the end: {T[c]}")
