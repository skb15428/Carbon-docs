# Purpose: step 2: what each round scores, checked on this book's own 230 interview-kit answers. Each answer is meant for the design and project rounds; how long is it out loud, and does it carry what interviewers listen for: a number, a trade-off, a failure, a measurement, a next step?
import re, statistics as st
from bookdata import load, words
SIGNS = {"a number": r"\d", "a trade-off": r"\b(but|instead|trade-?off|at the cost|costs?|cheaper|slower|faster)\b", "a failure or limit": r"\b(fail\w*|broke|wrong|didn’t|didn't|missed|lost|leak\w*|crash\w*|not enough)\b",
         "a measurement": r"\b(measured|tested|benchmark\w*|p50|p95|AUC|accuracy|of \d+)\b", "a next step": r"\b(next|then I’d|I’d (add|use|try|move)|would)\b"}
T = [t for t in load() if t["page"] and t["page"]["kit"]]; A = [t["page"]["kit"]["say"] for t in T]; W = [words(a) for a in A]
print(f"{len(A)} interview-kit answers: median {st.median(W):.0f} words, middle half {sorted(W)[len(W) // 4]}–{sorted(W)[3 * len(W) // 4]}; at about 150 spoken words a minute that is {st.median(W) / 150:.1f} minutes out loud")
for name, rx in SIGNS.items(): print(f"  with {name:20} {sum(bool(re.search(rx, a, re.I)) for a in A):4} of {len(A)}")
allc = [t for t, a in zip(T, A) if all(re.search(rx, a, re.I) for rx in SIGNS.values())]; print(f"  with all five: {len(allc)} of {len(A)}")
for v in range(1, 6):
    V = [a for t, a in zip(T, A) if t["volume"] == v]; n = [len(re.findall(r"\d[\d,.]*", a)) for a in V]
    print(f"  Volume {v}: {len(V):3} answers, median {st.median(words(a) for a in V):.0f} words, a median of {st.median(n):.0f} numbers in each")
Q = [q for t in T for q in t["page"]["qa"]]; L = [words(q[2]) for q in Q]
print(f"\n{len(Q):,} interview questions with written answers: median {st.median(L):.0f} words ({st.median(L) / 150 * 60:.0f} s out loud); the longest tenth over {sorted(L)[9 * len(L) // 10]} words")
print("round by round, the listener wants: screen: clear and short; coding: working, tested code and spoken reasoning; ML depth: why, not only what;")
print("  design: requirements, numbers, trade-offs, failures; project: problem, options, decision, result; values: a real situation and what you'd do differently")
