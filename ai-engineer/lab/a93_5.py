# Purpose: context recall and context precision without hand labels, the RAGAS way: a judge says whether the sources support the reference answer, and which passages are useful. Then checked against the truth, because here we know the right passage.
import numpy as np
from lab import p_yes, rerank
from a93_1 import SEARCH, ID
from a93_3 import auc
from evalset import run
from rag import P, TEXTS
R = [x for x in run("v2 + “only from the sources”") if x["ok"] and x["kind"] != "should refuse"][:30]
def recall_judge(ref, hits): return p_yes("Source:\n" + "\n\n".join(TEXTS[i] for i in hits) + f"\n\nStatement: {ref}\n\nIs the statement right according to the source? Reply only yes or no.")
def useful(q, i): return p_yes(f"Question: {q}\n\nPassage:\n{TEXTS[i]}\n\nDoes the passage contain the answer to the question? Reply only yes or no.")
def average_precision(flags): return float(np.mean([sum(flags[:i + 1]) / (i + 1) for i, f in enumerate(flags) if f])) if any(flags) else 0.          # RAGAS context precision: precision at every place that holds something useful
if __name__ == "__main__":
    f = SEARCH["word index (BM25)"]; rows = [(x, f(x["q"])[:3]) for x in R]; there = np.array([bool({ID[w] for w in x["where"]} & set(h)) for x, h in rows])
    print(f"{len(R)} questions, 3 passages each from the word index. Right passage really there: {there.sum()} = context recall {there.mean():.0%}")
    j = np.array([recall_judge(x["answer"], h) for x, h in rows]); print(f"judge “is the reference answer supported by the sources?”: says yes to {(j > .5).sum()} = {(j > .5).mean():.0%}; separates {auc(j[there], j[~there]):.2f}")
    truth = np.array([i in {ID[w] for w in x["where"]} for x, h in rows for i in h]); u = np.array([useful(x["q"], i) for x, h in rows for i in h]); r = np.concatenate([rerank(x["q"], [TEXTS[i] for i in h]) for x, h in rows])
    print(f"\nwhich passage is useful? {truth.sum()} of {len(truth)} really are"); [print(f"  {n:16} separates {auc(v[truth], v[~truth]):.2f}, says yes to {(v > .5).sum():2}, of them right {((v > .5) & truth).sum()}") for n, v in (("tiny judge", u), ("reranker", r))]
    ap = lambda v: np.mean([average_precision(list(v[k:k + 3])) for k in range(0, len(v), 3)]); print(f"\ncontext precision (by place): true {ap(truth):.2f}, with the tiny judge {ap(u > .5):.2f}, with the reranker {ap(r > .5):.2f}")
    print("\nby hand: useful, not, useful →", f"(1/1 + 2/3) / 2 = {average_precision([1, 0, 1]):.2f};  not, useful, useful → (1/2 + 2/3) / 2 = {average_precision([0, 1, 1]):.2f}")
