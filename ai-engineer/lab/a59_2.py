# Purpose: where does the answer get lost? Follows all 55 questions through the pipeline (found? used?) and tries out how many passages are good for the model.
from rag_first import P, Q, answer, right, search                             # the program above
known = [x for x in Q if x[2]]; print(" k | right passage found | answered right | tokens of sources (about)")
for k in (1, 2, 4, 8):
    H = [search(x[0], k) for x in known]; f = [any(h[0] in x[2] for h in hs) for x, hs in zip(known, H)]; a = [right(answer(x[0], hs), x[1]) for x, hs in zip(known, H)]
    print(f"{k:2} | {sum(f):13} of 55 | {sum(a):8} of 55 | {sum(len(h[3]) for hs in H for h in hs) // 55 // 4:6}")
    if k == 4: found, ok = f, a
gold = [right(answer(x[0], [p for p in P if p[0] in x[2]]), x[1]) for x in known]
print("\nthe 55 questions at k = 4:"); print(f"  answered right                                          {sum(ok):2}")
print(f"  wrong, although the passage was there:                  {sum(f and not o for f, o in zip(found, ok)):2}\n     of these right with the perfect passage alone:       {sum(f and not o and g for f, o, g in zip(found, ok, gold)):2}   → distracted by the others\n     wrong even then:                                     {sum(f and not o and not g for f, o, g in zip(found, ok, gold)):2}   → the model can't read it out (table, sum, wording)")
print(f"  the passage was not found:                              {sum(not f and not o for f, o in zip(found, ok)):2}   → search")
for kind in ("plain", "table", "code", "staff", "two sources"): i = [n for n, x in enumerate(known) if x[3] == kind]; print(f"  {kind:12} found {sum(found[n] for n in i):2}, right {sum(ok[n] for n in i):2} of {len(i)}")
