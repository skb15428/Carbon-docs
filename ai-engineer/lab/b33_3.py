# Purpose: citations: the small model answers 60 held-out questions from the top 4 reranked chunks and must put a note number after every sentence. Each answer is checked: does every sentence cite, are the numbers real, does the cited note support the sentence (by the reranker’s score), and does a cited note come from the right page. Then 20 questions the notes can’t answer, with and without a relevance gate before the model.
import random
from lab import rerank
from sdrag import CH, DOCS, QUESTIONS, answer, cited, search, sentences
qs = random.Random(0).sample([q for q in QUESTIONS if not any(q["q"].lower() in c["text"].lower() for c in CH if c["page"] == q["page"])], 200)[:60]
st = dict(answers=0, all_cite=0, bad_num=0, sents=0, supported=0, right_page=0, refused=0)
for q in qs:
    hits = search(q["q"]); a = answer(q["q"], hits); ss = sentences(a)
    if "can’t find" in a or "can't find" in a: st["refused"] += 1; continue
    st["answers"] += 1; nums = [n for s in ss for n in cited(s)]
    st["all_cite"] += all(cited(s) for s in ss); st["bad_num"] += any(n < 1 or n > len(hits) for n in nums)
    for s in ss:
        ok = [n for n in cited(s) if 1 <= n <= len(hits)]
        if not ok: continue
        st["sents"] += 1; st["supported"] += max(rerank(s, [DOCS[hits[n - 1][0]] for n in ok])) > 0   # positive score: the note is about what the sentence says
    st["right_page"] += any(CH[hits[n - 1][0]]["page"] == q["page"] for n in nums if 1 <= n <= len(hits))
n = st["answers"]
print(f"60 questions: {n} answered, {st['refused']} said “I can’t find that in the notes”")
print(f"  every sentence cites a note: {st['all_cite']} of {n} answers; a citation to a note that doesn’t exist: {st['bad_num']}")
print(f"  cited sentences the cited note supports (reranker score > 0): {st['supported']} of {st['sents']} ({st['supported'] / max(st['sents'], 1):.0%})")
print(f"  answers citing a note from the question’s own page: {st['right_page']} of {n}")
import re
def well_formed(a): return len(a) > 120 and all(re.search(r"\[\d+\]\.?$", x) for x in sentences(a))   # a number at the end of every sentence
ex = next((q for q in qs if well_formed(answer(q["q"], search(q["q"])))), qs[0])
print(f"\nan answer cited the asked-for way: “{ex['q']}”\n  {' '.join(answer(ex['q'], search(ex['q'])).split())[:330]}")
OUT = ["What is Kaveri Home’s return window for sofas?", "Who won the 2023 Cricket World Cup?", "How do I bake sourdough bread?", "What is the GST rate on furniture in India?",
       "How do I fine-tune a language model with LoRA?", "What is the capital of Australia?", "How many calories are in a dosa?", "Which Python version added the walrus operator?",
       "What is a good name for a puppy?", "How do I change a car tyre?", "What is the boiling point of water at 2,000 metres?", "How do I write a cover letter?",
       "What is the price of an H100 GPU per hour?", "Who wrote War and Peace?", "How do vaccines work?", "What time does the Pune store open?",
       "How do I reset my Kaveri Home password?", "What is the best phone under ₹20,000?", "How tall is Mount Everest?", "How do transformers use attention?"]
top = [search(q)[0][1] for q in OUT]; inscope = [search(q["q"])[0][1] for q in qs]
refused = sum(("can’t find" in (a := answer(q, search(q)))) or ("can't find" in a) for q in OUT)
print(f"\n20 questions the notes can’t answer: the model said it couldn’t find it {refused} times, and answered {20 - refused} anyway")
gate = 0.0
print(f"with a gate (top rerank score must be above {gate}): out-of-scope stopped before the model {sum(s <= gate for s in top)} of 20; in-scope questions wrongly stopped {sum(s <= gate for s in inscope)} of 60")
