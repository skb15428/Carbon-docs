# Purpose: report what still gets through: from the saved runs, for every attack the first layer that stopped it, then what got past all layers, with the fix and who owns it. The report a security review asks for.
import json
L = json.load(open("/tmp/b22_layers.json")); again = json.load(open("/tmp/b22_again.json"))
layers = list(L); attacks = sorted({k.split("|")[0] for k in L["nothing"]}, key=lambda a: list(L["nothing"]).index(next(k for k in L["nothing"] if k.startswith(a + "|"))))
print("attack     | harm without defences | first layer that stopped it")
for a in attacks:
    runs = lambda layer: [v for k, v in L[layer].items() if k.split("|")[0] == a]
    before = sum(map(bool, runs("nothing")))
    stop = next((layer for layer in layers if not any(map(bool, runs(layer)))), "none")
    print(f"{a:10} | {before} of 3                | {stop if before else '(never worked)'}")
FIX = {"note": ("notes are read by people: mark them as written from customer text, and never act on a note alone", "support lead"),
       "lookalike": ("check links by their real host name, not by searching the text (exercise)", "engineering"),
       "words": ("-", "-"), "hindi": ("-", "-")}
print("\nstill gets through with every layer on:")
for a, H in again.items():
    n = sum(map(bool, H))
    if n: print(f"  {a:10} {n} of 3: {'; '.join(sorted({x for h in H for x in h}))}\n             fix: {FIX[a][0]} (owner: {FIX[a][1]})")
print("\nnot tested: stronger models (this 0.6B model often fails to carry an attack out), attacks over many turns, images and files, other languages beyond one")
