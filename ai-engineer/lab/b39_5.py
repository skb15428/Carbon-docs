# Purpose: step 5: defending choices under questions. For each project's main decision, the four challenges interviewers make (why not the other option, how do you know, what if it were ten times bigger, what would make you change it), each answered with a number from the write-up. A check flags any answer without one.
import re
from projects import ALL
from b39_2 import cell
D = {"b33": [("Why rerank, if it costs 1.4 s?", f"It took the right page in the top 5 from {cell('b33', 'hybrid (RRF)')} to {cell('b33', 'hybrid + rerank')}; generation is the slower part, p95 {cell('b33', 'p95 latency')}."),
             ("How do you know the answers are right?", f"A cross-encoder judge checked against written answers: {cell('b33', 'Answers right')}; the small model as judge passed every wrong pairing, so it was dropped."),
             ("What if there were ten times the pages?", "BM25 and the vectors grow with the chunks, but reranking stays at the top 30, so the slow step doesn't grow; I'd re-run the 200-question eval."),
             ("What would make you change the design?", f"If most errors moved to search: today {cell('b33', 'Wrong: search missed')} search versus model misses, so the generator comes first.")],
     "b34": [("Why not a free agent? It's simpler.", f"On the same 26 tasks it got {cell('b34', 'Tasks right', 2)} right against {cell('b34', 'Tasks right')} and paid wrongly {cell('b34', 'Money paid wrongly', 2)}."),
             ("How do you know it's reliable, not lucky?", f"Each task ran 4 times; right in all 4: {cell('b34', 'Right in all 4 runs')} for the workflow, {cell('b34', 'Right in all 4 runs', 2)} for the free loop."),
             ("What if traffic were ten times higher?", f"₹{cell('b34', '₹ per 1,000').split(' / ')[0]} per 1,000 tasks on a large model; 10× is a cost question, not a design one, and approvals would need more people."),
             ("When would you let the model decide more?", "When an eval shows it matches the rules on real messages, starting with refusals, where a mistake costs a reply rather than money, and never amounts.")],
     "b35": [("Why fine-tune instead of a better prompt?", f"The best prompt got {cell('b35', 'Test, all three')}; the fine-tune {cell('b35', 'Test, all three', 2)} with a third of the tokens in, {cell('b35', 'Tokens in', 2).split(' / ')[0]} instead of {cell('b35', 'Tokens in').split(' / ')[0]}."),
             ("Why 8 bits, not 4?", f"4 bits erased the fine-tune, back to 13 of 36; the 8-bit file kept it, at {cell('b35', 'Model file', 2)}."),
             ("How do you know it didn't forget things?", f"Ordinary questions right: {cell('b35', 'Ordinary questions right')} before, {cell('b35', 'Ordinary questions right', 2)} after."),
             ("Would it be worth it at our traffic?", f"Per 1,000 messages {cell('b35', '₹ per 1,000')} → {cell('b35', '₹ per 1,000', 2)} at hosted prices; training took 39 minutes, so it pays back fast if quality holds.")]}
bad = 0
for k, qa in D.items():
    print(ALL[k]["name"])
    for q, a in qa:
        ok = bool(re.search(r"\d", a)); bad += not ok; print(f"  Q {q}\n    {'' if ok else '(no number!) '}{a}")
print(f"\n{sum(len(v) for v in D.values())} challenges answered; without a number: {bad}")
print("under pressure: agree with what's true in the challenge, give the number, say what would change your mind; never get defensive")
