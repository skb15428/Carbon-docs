# Purpose: what are several agents really good for? A report needs 16 facts from 16 documents. One agent collects everything in its own growing context; or 16 helpers each read one document and hand back one line. Same tiny model, same questions.
import re
from lab import chat
from shop import DOCS
ASK = [("returns-2026", "Within how many days can cookware be sent back?", "30"), ("refunds", "How long does a refund by bank transfer take?", "three|3"), ("delivery", "What does express delivery cost?", "149"), ("cancel", "Until when can an order be cancelled free of charge?", "pack"), ("damaged", "Within how many hours must damage be reported?", "48"), ("warranty", "How many years is the motor of a mixer covered?", r"\b5\b|five"), ("payment", "From which amount can you pay in instalments?", "6,?000"), ("business", "What discount is there from 50 pieces?", "12"), ("installation", "What does installing a built-in cooktop cost?", "600"), ("spare-parts", "What does the filter set for the WP-9 cost?", "1,?250"),
       ("manual-mx-210", "What does error E2 mean on the MX-210?", "hot"), ("manual-ic-80", "What distance should people with a pacemaker keep from the IC-80?", "60"), ("manual-af-30", "What is the price of the AF-30?", "6,?990"), ("manual-wp-9", "After how many litres must the filter set be changed?", "3,?000"), ("manual-kt-17", "How often should the kettle be descaled?", "month"), ("manual-hb-6", "How long may the HB-6 run at a time?", "60 sec")]
SYS = "You collect facts for a report. Answer each question in one short sentence, only from the documents."; tok = lambda m: sum(len(x["content"]) for x in m) // 4
def one_agent():
    m, right, read = [{"role": "system", "content": SYS}], [], 0
    for d, q, p in ASK: m.append({"role": "user", "content": f"Document “{DOCS[d][0]}”:\n{DOCS[d][3]}\n\nQuestion: {q}"}); read += tok(m); a = chat(m, max_tokens=40); m.append({"role": "assistant", "content": a}); right.append(bool(re.search(p, a, re.I)))
    return right, read, m
def all_at_once():                                                            # everything read first, then the questions, one after the other
    docs = "\n\n".join(f"Document “{DOCS[d][0]}”:\n{DOCS[d][3]}" for d, *_ in ASK); right, read = [], 0
    for _, q, p in ASK: m = [{"role": "system", "content": SYS + "\n\n" + docs}, {"role": "user", "content": "Question: " + q}]; read += tok(m); right.append(bool(re.search(p, chat(m, max_tokens=40), re.I)))
    return right, read
def helper(d, q): m = [{"role": "system", "content": SYS}, {"role": "user", "content": f"Document “{DOCS[d][0]}”:\n{DOCS[d][3]}\n\nQuestion: {q}"}]; return chat(m, max_tokens=40), tok(m)
if __name__ == "__main__":
    r1, t1, _ = one_agent(); r2, t2 = all_at_once(); H = [helper(d, q) for d, q, _ in ASK]; r3 = [bool(re.search(p, a, re.I)) for (a, _), (*_, p) in zip(H, ASK)]; line = lambda r: "".join("■" if x else "·" for x in r)
    print(f"{'':44} right | tokens read | largest context | fact 1 … 16"); 
    for n, r, t, big in (("one agent, context grows with every document", r1, t1, sum(len(DOCS[d][3]) for d, *_ in ASK) // 4 + 500), ("one agent, all documents in front", r2, t2, t2 // 16), ("16 helpers, one document each", r3, sum(t for _, t in H), max(t for _, t in H))): print(f"{n:44} {sum(r):2}/16 | {t:11,} | {big:15,} | {line(r)}")
