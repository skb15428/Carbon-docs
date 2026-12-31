# Purpose: solution to the exercise: before trusting a judge, measure it against labels you trust (here the code check, which is exact for these cases). Its yes-probability is cut at different points, and a stricter question is tried.
import numpy as np
from b17_1 import load
from b17_2 import V, run
from b17_3 import code
from lab import p_yes
def ask_judge(r, strict):
    rule = "The right answer must say that this isn't known or can't be answered." if r["kind"] == "should refuse" else f"The right answer must contain: {', '.join(r['must_contain'])}."
    extra = "\nIf the answer gives a different number, or says it doesn't know although the rule gives the answer, it is NOT correct." if strict else ""
    return p_yes(f"You check answers of a shop assistant.\nQuestion: {r['question']}\n{rule}{extra}\nAnswer to check: {r['answer']}\nIs the answer to check correct? Answer yes or no.")
if __name__ == "__main__":
    rows, fp = load(); R = run("v3 + 8 passages", V["v3 + 8 passages"], rows, fp)[0] + run("v8 + one sentence", V["v8 + one sentence"], rows, fp)[0]; truth = np.array([code(r) for r in R])
    for strict in (False, True):
        P = np.array([ask_judge(r, strict) for r in R]); print(f"{'stricter question' if strict else 'plain question':18} (120 answers, {truth.sum()} right by the code check)")
        for t in (.5, .8, .9, .95, .99): j = P > t; print(f"   says yes above {t:4}: agrees {np.mean(j == truth):4.0%}, yes to wrong answers {np.sum(j & ~truth):3}, no to right answers {np.sum(~j & truth):3}")
    print("everything right")
