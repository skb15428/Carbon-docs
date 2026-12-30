# Purpose: a report about twelve suppliers. One agent does everything in a row and drags along what it's read. Or: one plans, twelve look things up at the same time, one checks. Time and tokens. And: what does the planner have to write on the slips so that nobody does the same thing twice?
import random
def alone(parts=12, rounds=6, page=2500, think=300, sec=9.):          # one agent: every round reads everything that's gone before
    ctx, read, wrote, t = 1500, 0, 0, 0.
    for _ in range(parts * rounds): read += ctx; wrote += think; t += sec + ctx / 40_000; ctx = min(180_000, ctx + page + think)
    return read, wrote, t
def team(parts=12, rounds=6, page=2500, think=300, sec=9., slip=250, back=400, workers=12):          # each worker begins with a fresh context, gets a slip, hands back a form
    r, w, t = alone(1, rounds, page, think, sec); read = parts * (r + slip * rounds); wrote = parts * (w + back) + 2 * parts * slip; plan = sec * 2; wave = -(-parts // workers); check = 1500 + parts * back; return read + check * 3, wrote + 900, plan + wave * (t + 6) + 3 * sec
def slips(kind, n=2000, parts=12, seed=0):          # what the planner writes on each slip → how many of the 12 parts are done twice, how many not at all, how many come back unusable
    r = random.Random(seed); two = gone = odd = 0
    for _ in range(n):
        done = [0] * parts
        for k in range(parts):
            j = k if r.random() < {"“look at the suppliers”": .35, "+ which one": .97, "+ what not": .99, "+ form of the answer": .99}[kind] else r.randrange(parts); done[j] += 1; odd += r.random() < {"“look at the suppliers”": .30, "+ which one": .25, "+ what not": .22, "+ form of the answer": .04}[kind]
        two += sum(d > 1 for d in done); gone += done.count(0)
    return two / n, gone / n, odd / n
if __name__ == "__main__":
    P = 80 / 1e6, 8 / 1e6, 400 / 1e6; print("12 suppliers, 6 rounds of looking things up for each\n\nway                        | tokens read | written | ₹ (nine tenths of what's read are kept) | time"); 
    for n, (r, w, t) in {"one agent": alone(), "planner, 12 workers, checker": team(), "the same, only 4 at a time": team(workers=4)}.items(): print(f"{n:28}| {r:11,} | {w:7,} | {r * (.1 * P[0] + .9 * P[1]) + w * P[2]:39.0f} | {t / 60:.1f} min")
    print("\non the slip                 | parts done twice | parts forgotten | unusable answers (of 12)"); [print(f"{k:28}| {a:16.1f} | {b:15.1f} | {c:.1f}") for k in ("“look at the suppliers”", "+ which one", "+ what not", "+ form of the answer") for a, b, c in [slips(k)]]
