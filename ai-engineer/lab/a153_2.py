# Purpose: “revenue per customer” over 24 million orders that don't fit on one machine. How Spark does it: everybody adds up his own part, then the subtotals get sorted by customer, then added up. Really spread over processes, and the thing it stumbles over: one giant customer.
import multiprocessing as mp, time, numpy as np
def part(i, n=3_000_000, people=200_000): r = np.random.default_rng(i); return r.integers(0, people, n), r.gamma(2, 500, n)
def plain(i, k=4): c, a = part(i); return [(c[(c % k) == j], a[(c % k) == j]) for j in range(k)]          # sends every single order on
def subtotal(i, k=4): c, a = part(i); S = np.bincount(c, a, minlength=200_000); u = np.arange(200_000); return [(u[u % k == j], S[u % k == j]) for j in range(k)]          # adds up first, sends one line per customer
def reduce(P): c = np.concatenate([p[0] for p in P]); a = np.concatenate([p[1] for p in P]); return np.bincount(c, a, minlength=200_000).sum()
def skew(share, k=200, n=1_000_000, seed=0): r = np.random.default_rng(seed); c = np.where(r.random(n) < share, 7, r.integers(0, 200_000, n)); return np.bincount(c % k, minlength=k)
if __name__ == "__main__":
    print("8 parts of 3 million orders, 4 piles by customer number\nway                                   | sent from machine to machine | the same total")
    with mp.get_context("fork").Pool(2) as pool: A = [pool.map(f, range(2)) for f in (plain, subtotal)]          # two of the eight parts are enough to count
    for n, R in zip(("every order on its own", "each adds up its own part first"), A): mb = sum(c.nbytes + a.nbytes for P in R for c, a in P) / 1e6 * 4; print(f"{n:37} | {mb:25,.0f} MB | {sum(reduce([P[j] for P in R]) for j in range(4)):,.0f}")
    print("\n200 piles, one customer is a wholesaler with … of all orders\nshare | largest pile compared with a normal one"); [print(f"{s:5.0%} | × {(z := skew(s)).max() / np.median(z):.0f}") for s in (0, .01, .1, .3)]
    print("\n199 machines are finished and wait for one. Remedy: split the giant into 50 (customer 7-0 … 7-49), add up, then the 50 once more")
