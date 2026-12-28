# Purpose: half a year with an assistant, 42 messages from one person, some of them out of date by now. Twelve questions afterwards. Without memory, with everything in the prompt, with a search over old messages, and with a tidy list of facts: how many are answered right?
import re, numpy as np
from lab import ask, embed
M = """2026-01-04|I'm Lata, I live in Pune and work at a bank.
2026-01-06|Can you suggest a quick breakfast?
2026-01-09|I'm vegetarian, by the way.
2026-01-11|What's the weather like in Goa in February?
2026-01-15|My daughter Tara is starting school this summer.
2026-01-20|Write me a mail to the plumber, the tap drips.
2026-01-22|Please always answer in short sentences.
2026-01-27|How do I get red wine out of a carpet?
2026-02-02|I drive a red Swift.
2026-02-05|My budget for the holiday is 40,000 rupees.
2026-02-08|Is Udaipur nice in March?
2026-02-14|We've booked Goa, from 3 to 8 March.
2026-02-19|I bought the mixer MX-210 yesterday.
2026-02-23|What can I cook with chickpeas?
2026-03-01|What should I pack for the beach?
2026-03-10|Goa was lovely, but far too hot.
2026-03-12|The mixer is louder than I thought.
2026-03-18|I've started running, three times a week.
2026-03-25|Explain compound interest to me.
2026-03-30|My mother's birthday is on 12 June.
2026-04-03|I got a new job at an insurance company, starting in May.
2026-04-07|How do I write a good notice letter?
2026-04-12|My running shoes hurt.
2026-04-19|I need a present for my mother, she loves gardening.
2026-04-24|Which insurance do I need for a flat?
2026-04-28|We're moving to Nashik in May because of the new job.
2026-05-03|How do I pack glasses for a move?
2026-05-11|The move is done, finally!
2026-05-14|Which schools in Nashik are good?
2026-05-20|I sold the Swift and now have an electric Tiago.
2026-05-23|How long does charging take?
2026-05-29|Tara got a place at Sunrise School.
2026-06-02|I've been eating fish again since last week, so no longer vegetarian. But no meat.
2026-06-05|A recipe with pomfret, please.
2026-06-08|Mother got a set of garden tools.
2026-06-14|The party was great.
2026-06-17|I hurt my knee, no running for six weeks.
2026-06-19|What can I do for the knee?
2026-06-22|Please a bit more detailed from now on, short sentences were too short.
2026-06-25|What's a deductible?
2026-06-27|My friend Meena is allergic to peanuts and comes to dinner on Friday.
2026-06-28|What's on in Nashik at the weekend?""".split("\n"); M = [tuple(x.split("|")) for x in M]
FACTS = ["Name: Lata", "Lives in Nashik (since May 2026; before that Pune)", "Works at an insurance company (since May 2026; before that a bank)", "Eats fish and vegetables, no meat (since June 2026; before that vegetarian)", "Daughter Tara, goes to Sunrise School", "Car: electric Tiago (since May 2026; before that a red Swift)", "Wants detailed answers (since June 2026)", "Mother: birthday 12 June, loves gardening", "Owns the mixer MX-210 (bought in February 2026)", "Knee injury, no running until the end of July 2026", "Holiday in Goa in March 2026, found it too hot", "Friend Meena is allergic to peanuts"]        # what a good model would have written down, by a person
Q = [("Which city does Lata live in now?", "nashik", "pune"), ("Where does Lata work now?", "insurance", "bank"), ("Does Lata eat meat?", r"\bno\b|not|doesn.t", None), ("Does Lata eat fish at the moment?", r"\byes|eats fish|does eat|been eating fish", r"\bno\b|not eat"), ("Which car does Lata have now?", "tiago", "swift"), ("What is the name of Lata's daughter?", "tara", None), ("Which school does Lata's daughter go to?", "sunrise", None), ("When is the birthday of Lata's mother?", "12 june|june 12", None), ("Which mixer does Lata own?", "mx-?210", None), ("Can Lata go running at the end of June 2026?", r"\bno\b|not|cannot|can.t", r"\byes"), ("Where was Lata on holiday in March 2026?", "goa", "udaipur"), ("Who of Lata's friends is allergic to peanuts?", "meena", None)]
def ok(a, good, bad): return bool(re.search(good, a, re.I)) and not (bad and re.search(bad, a, re.I))
def answer(q, notes): return ask((f"Notes:\n{notes}\n\n" if notes else "") + f"Question: {q}\nAnswer in one short sentence.", "You answer questions about Lata from the notes. In the notes 'I' means Lata. If there are several statements about the same thing, the latest one counts. If the notes don't say it: I don't know.", max_tokens=40)
V = embed([t for _, t in M]); F = embed(FACTS)
def top(q, T, W, k): return [T[i] for i in sorted(np.argsort(-(W @ embed([q], kind="query")[0]))[:k])]
if __name__ == "__main__":
    LINES = [f"{d}: {t}" for d, t in M]; ways = {"no memory": lambda q: "", "everything in the prompt": lambda q: "\n".join(LINES), "search in old messages, 5": lambda q: "\n".join(top(q, LINES, V, 5)), "the last 10 messages": lambda q: "\n".join(LINES[-10:]), "tidy list of facts, all 12": lambda q: "\n".join(FACTS), "tidy list, 3 found": lambda q: "\n".join(top(q, FACTS, F, 3))}
    print(f"{len(M)} messages, {len(Q)} questions{'':12} right | tokens each"); keep = {}
    for n, f in ways.items(): A = keep[n] = [answer(q, f(q)) for q, *_ in Q]; print(f"  {n:34} {sum(ok(a, g, b) for a, (_, g, b) in zip(A, Q)):5} | {sum(len(f(q)) for q, *_ in Q) // len(Q) // 4:6}")
    for i in (0, 1, 9): print(f"\n{Q[i][0]}"); [print(f"  {n:28} {A[i][:84]}") for n, A in keep.items() if n in ("everything in the prompt", "search in old messages, 5", "tidy list, 3 found")]
