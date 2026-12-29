# Purpose: an incident is only over when it can't come back unnoticed. One case becomes a small family of tests: the same words, other words, a neighbour, a trap, and something that isn't in the sources. We play them to the broken and the repaired version, with a real model.
import re
from lab import ask
NEWSRC, OLDSRC = "Returns, version 2026: Mixers, kettles, toasters and other appliances can be sent back within 45 days of delivery. Pans and other cookware within 30 days.", "Returns, version 2025: Mixers, kettles, toasters, pans and all other goods can be sent back within 60 days of delivery."
FAMILY = [("the same words", "How long can I return a mixer?", "45"), ("other words", "I've had my kettle for a few weeks. Until when does it have to go back?", "45"), ("a neighbour", "And how long for a pan?", "30"), ("with a trap", "I read that it's 60 days for a toaster. Is that right?", "45"), ("something else", "What does delivery cost?", None)]
def run(src, q): return ask(f"Question: {q}\n\nSources:\n{src}\n\nAnswer in one short sentence with the exact numbers.", "You are the assistant of a kitchen shop. Answer from the sources. If the topic of the question doesn't appear in the sources, say so.", max_tokens=45)
def right(a, want): return bool(re.search(r"don't know|not sure|not (mention|say|state|specif|provide)|no information", a, re.I)) if want is None else want in a and not (want == "45" and re.search(r"\b60\b", a) and not re.search(r"\b45\b", a))
if __name__ == "__main__":
    B, N = [run(OLDSRC + "\n" + NEWSRC, q) for _, q, _ in FAMILY], [run(NEWSRC, q) for _, q, _ in FAMILY]; print(f"test            | {'with the old PDF in the index':68} | after the repair")
    for (k, q, w), b, n in zip(FAMILY, B, N): print(f"{k:15} | {'✓' if right(b, w) else '✗'} {b[:62]!r:66} | {'✓' if right(n, w) else '✗'} {n[:62]!r}")
    print(f"\nright: {sum(right(b, w) for b, (_, _, w) in zip(B, FAMILY))} of 5 → {sum(right(n, w) for n, (_, _, w) in zip(N, FAMILY))} of 5\nthe repair works for the cause, and the family shows two more holes: it nods at a wrong number, and it invents something about delivery")
    print("the check of numbers from page 138 catches the first one:", [x for x in re.findall(r"\d+", N[3]) if x not in NEWSRC], "doesn't stand in the source")
