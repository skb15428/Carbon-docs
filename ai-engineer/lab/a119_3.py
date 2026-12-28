# Purpose: the most dangerous pairs: nearly the same sentence, a different answer. Which similarity do they get? And what helps: compare numbers, names and small words, let a reranker look at both, or ask the small model?
import re, numpy as np
from lab import embed, p_yes, rerank
from twins import ASKED, OTHER, SAME, T
WORDS = set("""not no without with unused used fewer more minimum maximum express normal cancel change return repair buy pay pick benefits cost price take long often how much when from to""".split())
def facts(q): t = re.sub(r"[^\w\s-]", " ", q.lower()).split(); return {w for w in t if re.search(r"\d", w)}, {w for w in re.findall(r"\b[A-Z][a-z]+\b", q[1:])}          # numbers and names (words with a capital inside the sentence)
def guard(a, b): (n1, c1), (n2, c2) = facts(a), facts(b); return n1 == n2 and c1 == c2
if __name__ == "__main__":
    A = embed(ASKED, "bge", "query"); P = [(q, *max(((float(v), j) for j, v in enumerate(embed([q], "bge", "query")[0] @ A.T))), i, same) for same, X in ((True, SAME), (False, OTHER)) for i, q in X]; bad = sorted([p for p in P if not p[4]], key=lambda p: -p[1])
    print("sounds the same, is something else\nsimilarity | asked now                                        | stored"); [print(f"{s:10.3f} | {q:48} | {ASKED[j]}") for q, s, j, _, _ in bad[:8]]
    rr = {q: float(rerank(ASKED[j], [q])[0]) for q, s, j, _, _ in P}; yes = {q: p_yes(f"Question A: {ASKED[j]}\nQuestion B: {q}\nWould exactly the same answer be right for both questions? Answer yes or no.") for q, s, j, _, _ in P}; cut = lambda d, k: np.quantile([d[p[0]] for p in P if p[4]], k)
    print("\nsimilarity from 0.85, and then …                       | same meaning found | wrong answer given")
    for n, f in (("nothing else", lambda q, j: True), ("numbers and names must be the same", lambda q, j: guard(q, ASKED[j])), ("reranker compares both (strict)", lambda q, j: rr[q] > cut(rr, .4)), ("small language model asked “same answer?” (strict)", lambda q, j: yes[q] > cut(yes, .4)), ("numbers, names and similarity from 0.93", lambda q, j: guard(q, ASKED[j]) and float(embed([q], "bge", "query")[0] @ A[j]) > .93)):
        g = [(same, s >= .85 and j == i and f(q, j), s >= .85 and f(q, j)) for q, s, j, i, same in P]; print(f"{n:54} | {np.mean([a for s, a, _ in g if s]):18.0%} | {np.mean([b for s, _, b in g if not s]):.0%}")
