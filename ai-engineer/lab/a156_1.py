# Purpose: the first page of a design doc, twice. A small program reads it like a strict colleague: is there a number, a date, somebody who's got the problem, and does it say what will NOT be built?
import re
CHECK = {"who has the problem": r"\b(customers?|desk|team|users?|agents?)\b", "a number for today": r"\d+( ?%| of | hours| minutes| h\b)", "a goal with a number and a date": r"(to|under|over|from).{0,40}\d.{0,60}\b(by|until) \d|\bby (\d+ )?(jan|feb|mar|apr|may|jun)", "what it is NOT": r"\bnot\b.{0,60}\b(part|scope|goal|include|touch)|non-goals?", "why now": r"\b(because|since|costs us|every (day|week|month))\b"}
VAGUE = r"\b(better|improve|modern|smart|seamless|innovative|leverage|state.of.the.art|intelligent|optimi[sz]e|as soon as possible)\b"
def read(t): t = t.lower(); return [k for k, p in CHECK.items() if not re.search(p, t, re.S)], re.findall(VAGUE, t), len(t.split())
A = "We want to leverage a state-of-the-art LLM to improve the customer experience with an intelligent, seamless assistant. The solution will use RAG with a vector database and a modern microservice architecture. We should start as soon as possible."
B = "Customers wait 9 hours for an answer about returns; 41% have to write twice. That costs us 20 hours a week at the desk. Goal: raise the share solved with one contact from 41% to 60% by 30 Apr, with under 1% wrong information. Not part of this: refunds, complaints, other languages than English and Hindi. Why now: since October the terms have changed twice, and the desk can't keep up."
if __name__ == "__main__":
    for n, t in (("draft 1", A), ("draft 2", B)): miss, vague, k = read(t); print(f"{n} ({k} words)\n   missing: {', '.join(miss) or 'nothing'}\n   words that say nothing: {', '.join(vague) or 'none'}\n")
    print("draft 1 begins with the solution. Nobody can say afterwards whether it succeeded, because it doesn't say what would be different then")
