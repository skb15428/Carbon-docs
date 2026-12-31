# Purpose: step 4: forward-deployed roles. Their case round hands you a vague customer problem to break down. A checker for the seven things a good breakdown names, run on this book's four project write-ups, then the breakdown of one vague ask, step by step.
import re
PARTS = {"who uses it": r"\b(customer|user|support team|staff|reviewer|manager|team)s?\b", "the job to be done": r"\*\*Problem\.\*\*|problem", "a success number": r"\d+ of \d+|\d+%|p\d\d",
         "constraints": r"latency|cost|₹|budget|limit|cap|memory|MB|CPU|seconds?", "the data": r"\*\*Data\.\*\*|messages|pages|orders|documents|examples", "risks and failures": r"didn.t work|fail|wrong|risk|erased|missed",
         "a first step": r"\*\*Next\.\*\*|next|first"}
DOCS = {"B33 RAG write-up": "/tmp/b33/WRITEUP.md", "B34 agent write-up": "/tmp/b34/WRITEUP.md", "B35 fine-tune write-up": "/tmp/b35/WRITEUP.md", "B36 design note": "/tmp/b36/DESIGN.md"}
print(f"{'':24}" + "".join(f"{h:>8}" for h in ("who", "job", "number", "limits", "data", "risks", "first")))
for name, f in DOCS.items():
    t = open(f).read(); hits = [bool(re.search(rx, t, re.I)) for rx in PARTS.values()]
    print(f"{name:24}" + "".join(f"{'yes' if h else '-':>8}" for h in hits) + f"   {sum(hits)} of 7")
ASK = "“Our support team is drowning in emails. Can AI help?”"
STEPS = [("who uses it", "who sends the emails, who answers them, who decides what counts as solved?"), ("the job to be done", "which emails: where-is-my-order, refunds, complaints? which take the most time?"),
         ("a success number", "what would change in a month: hours saved, reply time, refunds paid wrongly (must stay 0)?"), ("constraints", "budget, languages, data that can't leave the country, a person on every refund?"),
         ("the data", "how many emails a day, labelled or not, which systems hold orders and refunds?"), ("risks and failures", "a wrong refund, a leaked address, an angry customer: which is worst, and who is told?"),
         ("a first step", "two weeks: sort last month's emails by intent, answer one kind with a draft for a person to send")]
print(f"\nthe vague ask {ASK} broken down, in the order to ask:")
for i, (p, q) in enumerate(STEPS, 1): print(f"  {i}. {p:20} {q}")
print("in the case round: ask before you design, write the seven down, say your assumptions, and end on a first step small enough to ship in two weeks")
