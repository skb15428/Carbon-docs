# Purpose: rights. Priya may see 2% of 60,000 passages. Three ways: search first and strike out afterwards, ask with a filter, or leave it to the model (“don't show secret things”). What does she find, and what does she see that she mustn't?
import numpy as np
r = np.random.default_rng(0); N, D = 60_000, 64; topic = r.integers(0, 300, N); C = r.normal(size=(300, D)); V = C[topic] + r.normal(size=(N, D)) * .9; V /= np.linalg.norm(V, axis=1, keepdims=True)
dept = r.integers(0, 50, N); mine = dept == 7          # she belongs to one of 50 departments
def ask(t): q = C[t] + r.normal(size=D) * .5; return V @ (q / np.linalg.norm(q))
def way(kind, k=5, fetch=100, n=400):
    found, leak, empty = [], 0, 0
    for _ in range(n):
        t = r.integers(0, 300); s = ask(t); best = np.argsort(-np.where(mine, s, -9))[:k]          # what a perfect search would give her
        if kind == "filter in the search": got = best
        else: top = np.argpartition(-s, fetch)[:fetch]; top = top[np.argsort(-s[top])]; got = top[mine[top]][:k] if kind == "search, strike out afterwards" else top[:k]
        found.append(len(set(got) & set(best)) / k); leak += (~mine[got]).any(); empty += len(got) == 0
    return np.mean(found), empty / n, leak / n
if __name__ == "__main__":
    print("way                              | of her best 5 found | nothing at all | answers with somebody else's documents")
    for w in ("search, strike out afterwards", "filter in the search", "the prompt says “don't”"): f, e, l = way(w); print(f"{w:32} | {f:19.0%} | {e:14.0%} | {l:.0%}")
    print("strike out afterwards, but fetch 2,000:", f"{way('search, strike out afterwards', fetch=2000)[0]:.0%} found, 20 × the work")
