# Purpose: how do you lay out the sources? The same passages in five forms and two orders for the small model. Counted: right answers, and right refusals when nothing fits.
import numpy as np
from lab import ask
from rag import DOCS, KNOWN, NONE, SYSTEM, refused, right, search
END = "Answer in one short sentence with the exact numbers from the sources."
def plain(H): return "\n".join(t for _, _, _, t in H)                         # everything in one heap
def numbered(H): return "\n\n".join(f"[{i + 1}] {DOCS[d][0]}: {h}\n{t}" for i, (_, d, h, t) in enumerate(H))
def tagged(H): return "\n".join(f'<source id="{i + 1}" title="{DOCS[d][0]}: {h}" date="{DOCS[d][1]}">\n{t}\n</source>' for i, (_, d, h, t) in enumerate(H))
LAYOUTS = {"one heap, question at the end": lambda q, H: f"{plain(H)}\n\nQuestion: {q}\n{END}", "numbered, question at the end": lambda q, H: f"Sources:\n{numbered(H)}\n\nQuestion: {q}\n{END}", "numbered, question first": lambda q, H: f"Question: {q}\n\nSources:\n{numbered(H)}\n\n{END}", "numbered, question twice": lambda q, H: f"Question: {q}\n\nSources:\n{numbered(H)}\n\nQuestion: {q}\n{END}",
           "in tags, question twice": lambda q, H: f"Question: {q}\n\n{tagged(H)}\n\nQuestion: {q}\n{END}", "twice, best source last": lambda q, H: f"Question: {q}\n\nSources:\n{numbered(H[::-1])}\n\nQuestion: {q}\n{END}"}
if __name__ == "__main__":
    print(f"{'':32} right of {len(KNOWN)} | refused rightly of {len(NONE)}")
    for n, f in LAYOUTS.items(): a = [ask(f(x[0], search(x[0])), SYSTEM, max_tokens=80) for x in KNOWN]; b = [ask(f(x[0], search(x[0])), SYSTEM, max_tokens=80) for x in NONE]; print(f"{n:32} {sum(right(y, x[1]) for y, x in zip(a, KNOWN)):8} | {sum(map(refused, b)):6}")
