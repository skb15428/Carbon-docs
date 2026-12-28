# Purpose: the word error rate by hand, and why it says little without tidying up. Then the real measurement on 20 sentences of the shop: how many words wrong, and are they the ones that matter (numbers, names, “not”)?
from lab import speak
from voices import LINES, align, text, wer, words
ref, hyp = "Please send the invoice to the office in Nashik.", "please send invoice to the of this in Nashik"
s, d, i = align(words(ref), words(hyp)); print(f"said:  {ref}\nheard: {hyp}\nreplaced {s}, left out {d}, added {i}: ({s} + {d} + {i}) ÷ {len(words(ref))} words = {(s + d + i) / len(words(ref)):.0%}\n")
for r, h in (("My number is nine eight two.", "my number is 982"), ("It costs Rs 1,500.", "it costs 1500 rupees"), ("I'd like to cancel.", "I would like to cancel")): print(f"{r:30} / {h:26} raw {wer([(r, h)], False):4.0%} | tidied up {wer([(r, h)]):.0%}")
P = [(t, text(speak(t)[0])) for t in LINES]; print(f"\n20 sentences, clean voice: raw {wer(P, False):.1%}, tidied up {wer(P):.1%} word error rate"); bad = [(r, h) for r, h in P if sum(align(words(r), words(h)))]; print(f"{len(bad)} sentences with a mistake:"); [print(f"  said:  {r}\n  heard: {h}") for r, h in bad[:4]]
KEY = {0: "1060", 4: "ladakh", 5: "9820044444", 9: "nashik", 13: "e6", 15: "pune", 19: "do not cancel"}; ok = {k: v in "".join(words(P[k][1])) or v in " ".join(words(P[k][1])) for k, v in KEY.items()}; print(f"\nthe words it's all about (numbers, places, “not”): {sum(ok.values())} of {len(KEY)} right; wrong: {[KEY[k] for k in ok if not ok[k]]}")
a, b = "do not cancel the order", "do cancel the order"; print(f"\n“{a}” heard as “{b}”: word error rate only {wer([(a, b)]):.0%}, meaning reversed")
