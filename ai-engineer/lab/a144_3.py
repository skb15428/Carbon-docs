# Purpose: something new is in the world: suddenly many customers ask about a thing that nobody's thought of. No counter shows it. We compare the questions of this week with those of the last one, find what has no neighbour there, and group it.
import numpy as np
from lab import embed
OLD = [f.format(i) for f in ("Where is my order {}?", "When will order {} arrive?", "I want to return order {}.", "Order {} arrived broken.", "Please send me the invoice for order {}.") for i in (4471, 8120, 9902, 1204)] + [f.format(w) for f in ("How do I clean the {}?", "My {} does not switch on.", "How long is the warranty on the {}?", "Which size does the {} have?", "Is the {} safe for children?") for w in ("kettle", "mixer", "toaster", "rice cooker")]
NEWS = ["Is my mixer affected by the recall?", "I read that kettles are being recalled. Mine too?", "What is this recall about?", "Do I get a new one because of the recall?", "The news says your mixer can catch fire!", "Is it true that the mixer is dangerous? It was on TV.", "Can I pay with the new UPI credit line?", "UPI credit does not work at the checkout.", "Does UPI on credit work with you?"]
if __name__ == "__main__":
    r = np.random.default_rng(1); usual = [OLD[i].replace("order", r.choice(["order", "parcel"])) for i in r.integers(0, len(OLD), 41)]; week = usual + NEWS; week = [week[i] for i in r.permutation(len(week))]; A, B = embed(OLD), embed(week); near = (B @ A.T).max(1); inside = (A @ A.T - 2 * np.eye(len(A))).max(1); lim = np.quantile(inside, .05); odd = [i for i in range(len(week)) if near[i] < lim]
    print(f"{len(week)} questions this week; without a neighbour in the last one (similarity under {lim:.2f}): {len(odd)}\nof those really new: {sum(week[i] in NEWS for i in odd)} of {len(NEWS)}, false alarms: {sum(week[i] not in NEWS for i in odd)}")
    G, left = [], odd[:]
    while left: s = left[0]; g = [i for i in left if B[i] @ B[s] > .72]; G.append(g); left = [i for i in left if i not in g]
    for g in sorted(G, key=len, reverse=True)[:3]: print(f"\ngroup with {len(g)}:"); [print("   ", week[i]) for i in g[:4]]
