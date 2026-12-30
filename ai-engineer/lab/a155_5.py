# Purpose: eight wishes from the house, five questions each. Two get built, two can be had more simply, four get a no, with a reason and a way out. The list is the same for everybody, that's why the no doesn't hurt.
ASK = ["real problem, with a number?", "can't be done more simply?", "a mistake is bearable?", "data there and allowed?", "somebody owns it afterwards?"]
IDEAS = {"assistant for return questions": (1, 1, 1, 1, 1), "drafts for the service desk": (1, 1, 1, 1, 1), "“where's my parcel” chatbot": (1, 0, 1, 1, 1), "summary of every meeting": (0, 0, 1, 1, 0), "AI decides on loans by itself": (1, 1, 0, 1, 1), "mood of staff from their mails": (0, 1, 0, 0, 0), "forecast of returns per product": (1, 0, 1, 1, 1), "chat with the terms of 2019": (1, 1, 1, 0, 1)}
def verdict(a):
    if not a[3]: return "no", "not with these data"
    if not a[2]: return "no", "as a suggestion for a person, yes"
    if not a[0]: return "no", "first find the number it's supposed to move"
    if not a[1]: return "simpler", "without a language model"
    return ("build", "test in three days") if a[4] else ("no", "nobody to look after it")
if __name__ == "__main__":
    print(f"{'wish':34} | " + " ".join("12345") + " | verdict"); out = {}
    for n, a in IDEAS.items(): v, w = verdict(a); out.setdefault(v, []).append(n); print(f"{n:34} | {' '.join('✓' if x else '✗' for x in a)} | {v:7} {w}")
    print("\n1 to 5:", "; ".join(ASK)); print({k: len(v) for k, v in out.items()}); print("\na no in three sentences: “I see the problem: 90 minutes a day go on it. With these data an answer would be wrong in every fifth case, and nobody would notice. I'd suggest …, that brings two thirds of it in a week.”")
