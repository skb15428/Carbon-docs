# Purpose: how many examples are enough? The same model, the same training time, with 25 to 1,600 different examples; checked on 100 messages written in known ways and on 100 from new people who write differently.
from tune import NEW, TEST, keep, make, score, tuned
if __name__ == "__main__":
    print("examples | known: tickets right | fields | new ways of writing: fields"); last = 0
    for n in (25, 50, 100, 200, 400, 800, 1600): m = keep(f"full-{n}", lambda: tuned(n)); a, b = score(m, TEST), score(m, NEW); print(f"{n:8} | {a['all']:20.0%} | {a['field']:6.0%} | {b['field']:.0%}", flush=True)
