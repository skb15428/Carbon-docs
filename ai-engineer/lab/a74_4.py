# Purpose: ask five times and take the majority. How much does that help? Measured with the tiny model (sorting 24 requests, temperature 0.9), and computed for models whose mistakes are independent or alike.
import json
from collections import Counter
from math import comb
import numpy as np
from desk import KIND, TASKS, chat
gold = ["status", "parcel", "stock", "stock", "price paid", "product", "delivered", "return", "product", "cancel", "cancel", "refund", "cancel", "parcel", "parcel", "cancel and refund", "stock", "refund", "cancel and refund", "cancel and refund", "return", "return", "refund", "other"]
def sort(task, seed, mixed):                                                  # mixed: the list of kinds is in a different order each time
    names = [str(n) for n in np.random.default_rng(seed).permutation(list(KIND))] if mixed else list(KIND); return json.loads(chat([{"role": "system", "content": "Sort the customer's message into one kind: " + ", ".join(names) + ". Reply with JSON: {\"kind\": …}"}, {"role": "user", "content": task}], max_tokens=20, temperature=.9, seed=seed, response_format={"type": "json_object", "schema": {"type": "object", "properties": {"kind": {"type": "string", "enum": names}}, "required": ["kind"]}}))["kind"]
for name, mixed in (("the same question five times", False), ("five times, the list in another order", True)):
    votes = [[sort(t, s, mixed) for s in range(5)] for t, *_ in TASKS]; one = np.mean([[v == g for v in V] for V, g in zip(votes, gold)]); top = [Counter(V).most_common(1)[0] for V in votes]; ok = np.array([t == g for (t, _), g in zip(top, gold)]); sure = np.array([n >= 4 for _, n in top])
    print(f"{name:38} one answer {one:.0%}, majority {ok.mean():.0%} | at least 4 of 5 agree: {sure.sum()} of 24, of these right {ok[sure].mean():.0%}" + (f", of the others {ok[~sure].mean():.0%}" if (~sure).any() else ""))
def maj(p, n): return sum(comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n // 2 + 1, n + 1))
rng = np.random.default_rng(0)
def alike(p, n, same): u = rng.random((200_000, 1)) < p; own = rng.random((200_000, n)) < p; copy = rng.random((200_000, n)) < same; return (np.where(copy, u, own).sum(1) > n / 2).mean()       # with chance "same" a voter copies the common answer
print("\none voter right in …      60%   70%   80%   90%"); [print(f"{n} voters, independent    {' '.join(f'{maj(p, n):5.0%}' for p in (.6, .7, .8, .9))}") for n in (3, 5, 9)]; print(f"5 voters, 60% alike      {' '.join(f'{alike(p, 5, .6):5.0%}' for p in (.6, .7, .8, .9))}"); print(f"5 voters, one at 40%     {maj(.4, 5):5.0%}   ← below one half voting makes it worse")
