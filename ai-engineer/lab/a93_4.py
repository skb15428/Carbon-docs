# Purpose: answer relevancy, i.e. does the answer fit the question at all? The RAGAS way: let a model guess the question from the answer and compare it with the real one. Beside it two simpler ways without a language model. Tested on five kinds of answers.
import numpy as np
from lab import ask, embed, rerank
from a93_3 import auc
from evalset import run
R = [x for x in run("v2 + “only from the sources”") if x["ok"] and x["kind"] != "should refuse"][:24]; Q, A = [x["q"] for x in R], [x["answer"] for x in R]
KINDS = {"right and to the point": A, "right, plus two sentences nobody asked for": [a + " By the way, our showroom in Pune is worth a visit. We also have a new range of kettles." for a in A], "true, but answers another question": A[9:] + A[:9],
         "evasive": ["That depends on a number of things. Please get in touch with our friendly support team."] * 24, "“I don’t know”": ["I don't know."] * 24}
def guessed(a): return ask(f"Answer: {a}\n\nWhich question does this answer? Write only the question.", max_tokens=40)
def back(q, a): V = embed([q, guessed(a)]); return float(V[0] @ V[1])          # RAGAS: how similar are the real question and the guessed one?
def direct(q, a): V = embed([q, a]); return float(V[0] @ V[1])
def pair(q, a): return float(rerank(q, [a])[0])
if __name__ == "__main__":
    S = {k: [np.array([f(q, a) for q, a in zip(Q, L)]) for f in (back, direct, pair)] for k, L in KINDS.items()}; good = S["right and to the point"]
    print(f"{'24 answers each':44} guess the question | vectors directly | reranker")
    for k, (b, d, p) in S.items(): print(f"{k:44} {b.mean():18.2f} | {d.mean():16.2f} | {p.mean():8.2f}")
    print("\nseparates from “right and to the point”:"); [print(f"{k:44} {auc(good[0], v[0]):18.2f} | {auc(good[1], v[1]):16.2f} | {auc(good[2], v[2]):8.2f}") for k, v in list(S.items())[1:]]
    print("\nexample"); [print(f"  {t:12} {x}") for t, x in (("question", Q[2]), ("answer", A[2]), ("guessed", guessed(A[2])), ("evasive →", guessed(KINDS["evasive"][0])))]
    wrong = [x for x in run("v2 + “only from the sources”") if not x["ok"] and x["kind"] != "should refuse" and "know" not in x["answer"]]; print(f"\n{len(wrong)} answers that are simply wrong: relevancy by reranker {np.mean([pair(x['q'], x['answer']) for x in wrong]):.2f}, right ones {good[2].mean():.2f}")
