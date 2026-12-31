# Purpose: exercise solution: choosing the refusal gate. The top rerank score of every question is known; pick the threshold on one half of the in-scope and out-of-scope questions (stop as many out-of-scope as possible while wrongly stopping at most 5% of real ones), then check it on the other half it never saw.
import random
from sdrag import CH, QUESTIONS, search
OUT = ["What is Kaveri Home’s return window for sofas?", "Who won the 2023 Cricket World Cup?", "How do I bake sourdough bread?", "What is the GST rate on furniture in India?",
       "How do I fine-tune a language model with LoRA?", "What is the capital of Australia?", "How many calories are in a dosa?", "Which Python version added the walrus operator?",
       "What is a good name for a puppy?", "How do I change a car tyre?", "What is the boiling point of water at 2,000 metres?", "How do I write a cover letter?",
       "What is the price of an H100 GPU per hour?", "Who wrote War and Peace?", "How do vaccines work?", "What time does the Pune store open?",
       "How do I reset my Kaveri Home password?", "What is the best phone under ₹20,000?", "How tall is Mount Everest?", "How do transformers use attention?"]
inscope = [q["q"] for q in random.Random(0).sample([q for q in QUESTIONS if not any(q["q"].lower() in c["text"].lower() for c in CH if c["page"] == q["page"])], 200)]
s_in = [search(q)[0][1] for q in inscope]; s_out = [search(q)[0][1] for q in OUT]
rng = random.Random(1); idx_in, idx_out = list(range(len(s_in))), list(range(len(s_out))); rng.shuffle(idx_in); rng.shuffle(idx_out)
tune = ([s_in[i] for i in idx_in[:100]], [s_out[i] for i in idx_out[:10]]); test = ([s_in[i] for i in idx_in[100:]], [s_out[i] for i in idx_out[10:]])
def rates(t, data): ins, outs = data; return sum(s <= t for s in outs) / len(outs), sum(s <= t for s in ins) / len(ins)
print(f"{'threshold':>9} {'out-of-scope stopped':>21} {'real questions stopped':>23}   (tuning half)")
for t in (-8, -6, -4, -2, 0):
    a, b = rates(t, tune); print(f"{t:9} {a:21.0%} {b:23.0%}")
ok = [t / 10 for t in range(-110, 30) if rates(t / 10, tune)[1] <= .05]
best = max(ok, key=lambda t: (rates(t, tune)[0], -t))
a, b = rates(best, tune); ta, tb = rates(best, test)
print(f"\nchosen on the tuning half: {best:.1f} (stops {a:.0%} of out-of-scope, {b:.0%} of real questions)")
print(f"on the half it never saw: stops {ta:.0%} of out-of-scope and {tb:.0%} of real questions")
print(f"the earlier gate at 0.0 on the same unseen half: {rates(0, test)[0]:.0%} and {rates(0, test)[1]:.0%}")
assert b <= .05 and tb <= .10 and ta >= .5
print("everything right")
