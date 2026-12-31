# Purpose: step 3: "why this company?", measured. Two answers for an invented company, Tara AI (support agents for banks): one generic, one specific. Counts praise words that fit any company, references to what this company does, your own evidence with numbers, and what you would do first.
import re
GENERIC = ("I've always been passionate about AI, and Tara is an innovative, cutting-edge company with an amazing culture. I want to work on world-class problems "
           "and grow my career with a fast-growing team. I believe AI will change the world, and I'd love to be part of that journey.")
SPECIFIC = ("You build support agents for banks, where a wrong refund or a wrong balance costs real money, and your engineering posts say most of the work is evaluation and guardrails, not the model. "
            "That's the part I'm best at: in my refund-desk agent I moved every money decision into code and got 0 wrong payments against 6 for a free agent loop, "
            "and in a bank-routing take-home I answered 84% of messages automatically with 97.8% of them right. "
            "I'd want to start on the evaluation set for one product and the routing of unsure messages to people. "
            "And I want to learn how you run evals on customers' real messages without the data leaving the bank.")
PRAISE = r"passionate|innovative|cutting-edge|amazing|world-class|fast-growing|change the world|journey|exciting|great culture|culture|dream"
THEM = r"\byou(r)?\b|\bTara\b"; EVID = r"\bI\b[^.]*\d"; FIRST = r"\bI'd want to start|\bfirst\b|\bstart on\b"; LEARN = r"\blearn\b"
def check(t):
    s = re.split(r"(?<=[.!?])\s+", t)
    return {"words": len(t.split()), "seconds": round(len(t.split()) / 150 * 60), "praise words": len(re.findall(PRAISE, t, re.I)), "about them": sum(bool(re.search(THEM, x)) for x in s),
            "your evidence, with a number": sum(bool(re.search(EVID, x)) for x in s), "what you'd do first": bool(re.search(FIRST, t)), "what you want to learn": bool(re.search(LEARN, t))}
print(f"{'':30}{'generic':>9}{'specific':>10}")
g, s = check(GENERIC), check(SPECIFIC)
for k in g: print(f"{k:30}{str(g[k]):>9}{str(s[k]):>10}")
print("the generic answer fits any company, so it tells them nothing; the specific one names their problem, your proof and your first step")
print("three parts, under a minute: what they do that you care about, why you can help (one number), what you'd do and learn first")
