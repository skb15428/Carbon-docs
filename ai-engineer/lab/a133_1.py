# Purpose: a search model from the shelf, and a shop in which the service desk says “Falcon”, “yellow label” and “ghost parcel”. How often does it find the right passage, before and after a minute of training with 108 questions? And what does that cost compared with fine-tuning the language model?
from finder import desk, exam, keep, places, show, train, IDS, Enc
if __name__ == "__main__":
    a, b = Enc(), keep("first", lambda m: train(m, desk(0), steps=30)); print("right passage first / among the first 4 | in-house words | new combinations | 55 ordinary questions")
    print(f"{'from the shelf':38} | {show(exam(a))}\n{'after 30 steps (about a minute)':38} | {show(exam(b))}")
    for q in ("Monday box: do we send the rest?", "how heavy is the Falcon?"): print(f"\n“{q}”\n   before: {IDS[int(places(a, [q])[0, 0])]}\n   after:  {IDS[int(places(b, [q])[0, 0])]}")
    n = sum(p.numel() for p in a.parameters()); print(f"\nsize: {n / 1e6:.0f} million weights, a language model with 8 billion is {8e9 / n:.0f} × as large; 108 questions instead of 1,500 tickets")
