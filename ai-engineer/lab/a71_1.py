# Purpose: read everything or look it up? The tiny model gets the shop's whole public handbook in front of every question, or only the 4 best passages. Counts right answers, tokens and seconds, with 51 questions that have an answer and 9 that don't.
import time
from lab import ask, _run
from rag import *
BOOK = "\n\n".join(f"{DOCS[d][0]}: {h}\n{t}" for i, (_, d, h, t) in enumerate(P) if PUBLIC[i])
def whole(q): return ask(f"The shop's handbook:\n{BOOK}\n\nQuestion: {q}\nAnswer in one short sentence with the exact numbers from the handbook.", SYSTEM, max_tokens=80)
size = lambda t: len(t) / 3.6                                                 # characters per token, roughly
if __name__ == "__main__":
    print(f"the whole public handbook: {PUBLIC.sum()} passages, about {size(BOOK):,.0f} tokens")
    for name, f, tokens in (("whole handbook", whole, size(BOOK)), ("4 passages", lambda q: answer(q, search(q)), sum(size(sources(search(q))) for q, *_ in KNOWN) / len(KNOWN))):
        t = time.time(); ok = sum(right(f(q), a) for q, a, *_ in KNOWN); no = sum(refused(f(q)) for q, *_ in NONE)
        print(f"  {name:16} right {ok} of {len(KNOWN)}   refused {no} of {len(NONE)}   {tokens:6,.0f} tokens per question")
