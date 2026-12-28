# Purpose: faithfulness, i.e. is everything the answer claims in the sources? 48 answers of three sentences each, half of them with exactly one invented sentence. Compared: the judge reads the whole answer, or each sentence alone; plus the free check of the numbers.
import re, numpy as np
from lab import p_yes, embed
from a91_1 import T
WORD = {w: str(k) for k, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())} | {"forty-five": "45", "fifteen": "15", "thirty": "30", "sixty": "60"}
def nums(t): return {WORD.get(x, x.replace(",", "")) for x in re.findall(r"\d[\d,]*|" + "|".join(sorted(map(re.escape, WORD), key=len, reverse=True)), t.lower())}
def auc(good, bad): return float(np.mean([(g > np.array(bad)).mean() + .5 * (g == np.array(bad)).mean() for g in good]))
def answer(i, bad=None): J = [i, (i + 7) % 24, (i + 13) % 24]; return [T[j][0] for j in J], [T[j][2] if n == bad else T[j][1] for n, j in enumerate(J)], [n != bad for n in range(3)]
CASES = [answer(i) for i in range(24)] + [answer(i, i % 3) for i in range(24)]          # (sources, sentences of the answer, which of them are supported)
def supported(source, claim): return p_yes(f"Source:\n{source}\n\nStatement: {claim}\n\nIs the statement right according to the source? Reply only yes or no.")
def best(src, claim): V = embed(src + [claim]); return src[int(np.argmax(V[:-1] @ V[-1]))]          # the passage that fits this sentence best
if __name__ == "__main__":
    clean = np.array([all(ok) for *_, ok in CASES]); whole = np.array([supported("\n".join(s), " ".join(c)) for s, c, _ in CASES]); all3 = [[supported("\n".join(s), x) for x in c] for s, c, _ in CASES]; one = [[supported(best(s, x), x) for x in c] for s, c, _ in CASES]
    n_ok = np.array([all(nums(x) <= nums(" ".join(s)) for x in c) for s, c, _ in CASES])
    print("Is anything in this answer invented? (24 clean, 24 with one invented sentence)   separates")
    for name, v in (("judge reads the whole answer", whole), ("sentence by sentence, the lowest value counts", [min(x) for x in all3]), ("sentence by sentence, each with its best passage only", [min(x) for x in one])): v = np.array(v); print(f"  {name:72} {auc(v[clean], v[~clean]):.2f}")
    print(f"  {'numbers check (no model)':72} catches {(~n_ok & ~clean).sum()} of 24, wrongly accuses {(~n_ok & clean).sum()}")
    ok = np.array([o for *_, k in CASES for o in k]); p = np.array([x for r in one for x in r]); cut = max(np.unique(p), key=lambda t: ((p >= t) & ok).sum() / ok.sum() + ((p < t) & ~ok).sum() / (~ok).sum()); print(f"\nper sentence ({ok.sum()} supported, {(~ok).sum()} invented): separates {auc(p[ok], p[~ok]):.2f}; limit {cut:.3f}: finds {((p < cut) & ~ok).sum()} of {(~ok).sum()} invented, accuses {((p < cut) & ok).sum()} of {ok.sum()} right ones")
    F = np.array([np.mean([x >= cut for x in r]) for r in one]); print(f"faithfulness = supported sentences / all sentences: clean answers {F[clean].mean():.0%} (really 100%), the others {F[~clean].mean():.0%} (really 67%)")
    low = np.array([min(x) < cut for x in one]); print(f"judge and numbers together: catch {((low | ~n_ok) & ~clean).sum()} of 24, wrongly accuse {((low | ~n_ok) & clean).sum()} of 24 clean answers")
    s, c, k = CASES[24 + 3]; print("\nexample:"); [print(f"  {'in the source' if a else 'invented     '} | judge {v:.3f} | {x}") for x, a, v in zip(c, k, one[24 + 3])]
