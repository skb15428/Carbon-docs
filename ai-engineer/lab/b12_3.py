# Purpose: step 3: citations. The model says which source it used, as [2]. Then the program checks it: does that source exist, and does it really contain the number in the answer? A citation that isn't checked is decoration.
import re, numpy as np
from b12_1 import Library, load
from b12_2 import SYSTEM, exam, sources
from lab import ask
from shop import right
def cited(q, parts): return ask(f"Question: {q}\n\nSources:\n{sources(parts)}\n\nQuestion: {q}\nAnswer in one short sentence with the exact numbers from the sources. After the sentence, write the number of the source you used in square brackets, like [2].", SYSTEM, max_tokens=80)
def check(answer, parts, x):
    n = [int(i) for i in re.findall(r"\[(\d+)\]", answer)]; valid = [i for i in n if 1 <= i <= len(parts)]
    holds = bool(valid) and all(all(re.search(rf"(?<![\d,.])(?:{p})", parts[i - 1][3], re.I) for p in x[1]) for i in valid)          # does every cited source contain the fact?
    return {"has a citation": bool(n), "only existing ones": bool(n) and len(valid) == len(n), "cited source holds the fact": holds, "answer right": right(answer, x[1]), "right AND supported": right(answer, x[1]) and holds}
if __name__ == "__main__":
    L = Library(load()); good, _ = exam(); R = []
    for x in good: P = L.search(x[0]); a = cited(x[0], P); R.append(check(a, P, x))
    for k in R[0]: print(f"{k:30} {np.mean([r[k] for r in R]):4.0%}")
    x = good[1]; P = L.search(x[0]); print(f"\nexample: {x[0]}\n   {cited(x[0], P)}\n   source {re.findall(r'\[(\d+)\]', cited(x[0], P))[:1]}: {P[0][1]['title']}: {P[0][2]}")
    wrong = [(x, cited(x[0], L.search(x[0]))) for x, r in zip(good, R) if r["answer right"] and not r["cited source holds the fact"]]; print(f"\nright answer, but the citation doesn't hold it: {len(wrong)}" + (f", e.g. {wrong[0][0][0]!r} → {wrong[0][1]!r}" if wrong else ""))
