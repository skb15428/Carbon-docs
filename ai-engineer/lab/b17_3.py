# Purpose: step 3: marking. A code check (the number must be there; a refusal for the cases that should refuse) and a judge (the small model, asked yes or no, with and without the reference). Where do they disagree, and who's right?
import evalset as E
from b17_1 import load
from b17_2 import V, run
from lab import p_yes
from shop import refused, right
def code(r): return refused(r["answer"]) if r["kind"] == "should refuse" else right(r["answer"], r["must_contain"]) and not refused(r["answer"])
def judge(r, ref=True):
    what = ("The right answer must say that this isn't known or can't be answered." if r["kind"] == "should refuse" else f"The right answer must contain: {', '.join(r['must_contain'])}.") if ref else "Judge by your own knowledge."
    return p_yes(f"You check answers of a shop assistant.\nQuestion: {r['question']}\n{what}\nAnswer to check: {r['answer']}\nIs the answer to check correct? Answer yes or no.") > .5
if __name__ == "__main__":
    rows, fp = load(); R, _ = run("v3 + 8 passages", V["v3 + 8 passages"], rows, fp); c = [code(r) for r in R]; j = [judge(r) for r in R]; j0 = [judge(r, False) for r in R]
    print(f"v3, 60 answers: code check says right {sum(c)}, judge with the reference {sum(j)}, judge without it {sum(j0)}")
    print(f"judge agrees with the code check: with the reference {sum(a == b for a, b in zip(c, j)) / 60:.0%}, without it {sum(a == b for a, b in zip(c, j0)) / 60:.0%}")
    for name, cond in (("judge yes, code no", lambda a, b: b and not a), ("judge no, code yes", lambda a, b: a and not b)):
        d = [r for r, a, b in zip(R, c, j) if cond(a, b)]; print(f"\n{name}: {len(d)}"); [print(f"   {r['question'][:46]:46} must contain {'/'.join(r['must_contain']) or '(refuse)':10} → {r['answer'][:70]!r}") for r in d[:4]]
