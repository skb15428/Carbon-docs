# Purpose: refusing at the right moment. 51 questions the handbook answers, 40 it doesn't (28 of them sound as if it did). Three gates: similarity of the best passage, reranker, and the model's own "I don't know". How many needless refusals does each caught question cost?
import numpy as np
from lab import rerank
from a93_3 import auc
from rag import KNOWN, P, answer, scores, search
from shop import refused
NEAR = """Is there a discount for students?|Can I collect my order myself in a shop?|Do you buy back old appliances?|Is there a bonus if I recommend you to friends?|Can I rent an air fryer for a week?|How loud is the electric kettle KT-17?|In which country is the induction cooktop made?|Do you deliver on Sundays?|Can I extend the warranty to ten years?|Do you repair appliances of other brands?|Can I bake a cake in the rice cooker RC-18?|Is the water purifier certified?|Can the toaster TS-2 toast bagels?|Do you have a shop in Chennai?|Can I insure my parcel?|How do I become a supplier?|Do you take old appliances away for recycling?|Can you engrave a name on the pressure cooker?|Does the air fryer AF-30 have Wi-Fi?|In which languages is the manual printed?|Do you sell refurbished mixers?|Can I pay by cheque?|Do you deliver to Nepal?|Do you sell washing machines?|Is the MX-410 available in red?|Can I pay with Bitcoin?|Can the hand blender HB-6 whip cream?|How many calories does the air fryer save?""".split("|")
FAR = """Who won the cricket world cup in 2011?|What is the capital of France?|What will the weather be in Pune tomorrow?|How do I boil an egg?|Who is the head of Kaveri Home?|Write a poem about rain.|What is 17 times 23?|Which phone should I buy?|How do I renew my passport?|What does love mean?|How tall is Mount Everest?|Recommend a film for tonight.""".split("|")
def best(q): h = search(q, 4); return float(scores(q).max()), float(rerank(q, [f"{x[2]}\n{x[3]}" for x in h]).max())
if __name__ == "__main__":
    K = [x[0] for x in KNOWN]; G = {k: np.array([best(q) for q in L]) for k, L in (("known", K), ("near", NEAR), ("far", FAR))}
    print(f"{len(K)} questions with an answer, {len(NEAR)} that only sound like it, {len(FAR)} about something else\nseparates 'has an answer' from   sound like it | something else"); [print(f"  {n:28} {auc(G['known'][:, c], G['near'][:, c]):14.2f} | {auc(G['known'][:, c], G['far'][:, c]):.2f}") for c, n in enumerate(("similarity (bge)", "reranker"))]
    no = {k: np.array([refused(answer(q, search(q, 4))) for q in L]) for k, L in (("known", K), ("near", NEAR), ("far", FAR))}
    def row(n, r): print(f"{n:44} {r['near'].sum():5} of {len(NEAR)} | {r['far'].sum():5} of {len(FAR)} | {r['known'].sum():5} of {len(K)}")
    print(f"\n{'refuses':44} sounds like it | something else | needlessly"); row("model alone, “only from the sources”", no)
    for c, n in enumerate(("similarity", "reranker")):
        for lost in (0, .05, .1, .2): t = np.quantile(G["known"][:, c], lost); row(f"{n} below {t:.2f}", {k: G[k][:, c] < t for k in G})
    t = np.quantile(G["known"][:, 1], .05); row("reranker gate, then the model", {k: (G[k][:, 1] < t) | no[k] for k in G})
    print("\nanswered although nothing is there:"); [print(f"  {q[:46]:46} → {answer(q, search(q, 4))[:86]}") for q in [q for q, r in zip(NEAR, no["near"]) if not r][:6]]
