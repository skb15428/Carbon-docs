# Purpose: what does a question cost if the model reads everything each time, looks things up, or was trained on it? With and without prompt caching, for different sizes and different numbers of questions, in rupees per month.
IN, OUT, HIT, WRITE = 80e-6, 400e-6, 8e-6, 100e-6; ANSWER = 200 * OUT; HOURS = 24 * 30                                         # ₹ per token: input, output, from the cache, writing into the cache (1.25 × input)
def long_context(tokens, questions, cache=True):                              # the cache lives for 5 minutes after the last use
    if not cache: return questions * (tokens * IN + ANSWER)
    import math; gap = HOURS * 60 / questions; miss = math.exp(-5 / gap)      # questions arrive at random: how often is the pause longer than 5 minutes?
    return questions * (tokens * (miss * WRITE + (1 - miss) * HIT) + ANSWER)
def rag(tokens, questions): return 3000 + questions * (2500 * IN + ANSWER + .05)                                        # search, 4 to 8 passages with rules, reranker; ₹3,000 a month for the database
def tuned(tokens, questions): return 4 * (tokens * 20 * 900e-6 + 5 * 300) + 250 * HOURS + questions * 0.02               # trained anew every week: 20 examples per passage, 5 hours of checking; own GPU day and night
print(f"{'₹ per month':34}{'read all':>12}{'+ cache':>12}{'look up':>12}{'own model':>12}")
for tokens, name in ((3_900, "handbook, 3,900 tokens"), (50_000, "folder, 50,000"), (400_000, "shelf, 400,000")):
    for q in (1_000, 100_000): print(f"  {name:22} {q:7,} q {long_context(tokens, q, False):12,.0f}{long_context(tokens, q):12,.0f}{rag(tokens, q):12,.0f}{tuned(tokens, q):12,.0f}")
print("\nup to how many tokens is 'read all with cache' cheaper than looking up?")
for q in (300, 1_000, 10_000, 100_000, 1_000_000):
    lo, hi = 0, 5_000_000
    while hi - lo > 10: mid = (lo + hi) // 2; lo, hi = (mid, hi) if long_context(mid, q) < rag(mid, q) else (lo, mid)
    print(f"  {q:9,} questions a month: {lo:8,} tokens")
