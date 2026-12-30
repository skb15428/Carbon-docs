# Purpose: may an answer be served from the store? For “capital of Peru” for a month, for “result of the match” for seconds. One time for all, or one per kind of question? A day with 200,000 questions: share from the store, and share of outdated ones.
import random
KIND = {"timeless": (.45, 1e9, 30 * 86400), "this year": (.30, 20 * 86400, 86400), "news": (.18, 5400, 300), "live (scores, prices)": (.07, 60, 0)}          # share; the truth changes on average every … seconds; how long we keep it
def day(ttl, n=200_000, seed=0):
    r = random.Random(seed); store, hit, old, by = {}, 0, 0, {}
    for i in range(n):
        t = i * 86400 / n; k = r.choices(list(KIND), [v[0] for v in KIND.values()])[0]; q = (k, int(r.paretovariate(.55)) % 30_000); life = ttl if ttl is not None else KIND[k][2]
        if q in store and t - store[q] < life: hit += 1; stale = r.random() < 1 - 2.718281828 ** (-(t - store[q]) / KIND[k][1]); old += stale; by[k] = by.get(k, 0) + stale
        else: store[q] = t
    return hit / n, old / n, by
if __name__ == "__main__":
    print("how long an answer's kept | from the store | outdated answers shown"); [print(f"{n:25} | {h:14.0%} | {o:.1%}") for n, t in (("never", 0), ("5 minutes for all", 300), ("1 hour for all", 3600), ("1 day for all", 86400), ("by kind of question", None)) for h, o, _ in [day(t)]]
    print("outdated with “1 day for all”:", {k: v for k, v in sorted(day(86400)[2].items(), key=lambda x: -x[1])})
