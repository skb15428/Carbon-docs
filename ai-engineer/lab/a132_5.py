# Purpose: the points go up, the tickets get worse. Once we reward only what can be checked without the right answer (is it in the text?), once we also want it short. What does the model do with that?
from a132_3 import v3
from a132_4 import KEYS, TEST, fields, line, start, trained
from prefer import ASK, dec, enc, score
def in_text(q, t): return v3(q, t)          # looks sensible: all the keys, words from the message, allowed values
def short(q, t): return .5 * (t.strip().startswith("{")) + .5 * max(0, 1 - len(enc(t)) / 60)          # “please keep it short”
if __name__ == "__main__":
    print("reward “occurs in the text, allowed values”:"); a = trained("grpo-text", in_text, 60, 5e-5); print("reward “begins with { and is short”:"); b = trained("grpo-short", short, 60, 5e-5); print(f"\n{'':24} | tickets | JSON | " + " | ".join(f"{k:5}" for k in KEYS)); [print(f"{n:24} | {line(fields(m))}") for n, m in (("before", start()), ("“in the text”", a), ("“short”", b))]; W = b.write([ASK(q) for q, _ in TEST[:3]]); print("\nwhat “short” writes now:", W)
