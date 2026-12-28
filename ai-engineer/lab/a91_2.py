# Purpose: exact checks first. How far do you get with a few lines of program on the same 48 answers? Compares: exactly the same text; cleaned up the same; the same numbers; numbers + "not / before / after / until"; and the tiny model asked whether both sentences say the same.
import re, numpy as np
from a91_1 import T, report
from lab import p_yes
NUM = {"one": 1, "two": 2, "three": 3, "third": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "twelve": 12, "forty": 40, "year and a half": 18, "a year": 12, "once a year": 12}
def numbers(t):
    t = t.lower().replace("forty-five", "45").replace(",", "")
    for w, v in sorted(NUM.items(), key=lambda x: -len(x[0])): t = re.sub(rf"\b{w}\b", f" {v} ", t)
    return set(re.findall(r"\d+", t))
SIGN = {"no": r"\b(not|never|no|isn't|aren't|excluded|nothing|free|dry)\b|n't\b", "before": r"\b(before|first|until|as long as|up to|not earlier)\b", "after": r"\b(after|from)\b", "or": r"\bor\b", "weekend": r"\bweekends?\b"}
signs = lambda t: {k for k, p in SIGN.items() if re.search(p, t.lower())}
def judge(ref, a): return p_yes(f"Sentence 1: {ref}\nSentence 2: {a}\n\nDo both sentences give the same information? Reply yes or no.")
C = {"exactly the same text": lambda r, a: r == a, "the same after cleaning up": lambda r, a: re.sub(r"\W+", " ", r.lower()) == re.sub(r"\W+", " ", a.lower()), "the same numbers": lambda r, a: numbers(r) == numbers(a), "numbers + not, before, after …": lambda r, a: numbers(r) == numbers(a) and signs(r) == signs(a), "tiny model: “the same?”": lambda r, a: judge(r, a) > .5}
if __name__ == "__main__":
    print(f"24 right answers in other words, 24 wrong ones\n{'check':34} accepts right ones | rejects wrong ones")
    for n, c in C.items(): print(f"{n:34} {sum(c(r, g) for r, g, _ in T):10} of 24  | {sum(not c(r, b) for r, _, b in T):10} of 24")
    report("\ntiny model, as a number", [judge(r, g) for r, g, _ in T], [judge(r, b) for r, _, b in T])
    print("numbers alone overlook, e.g.: " + "; ".join(b for r, _, b in T if numbers(r) == numbers(b))[:210])
