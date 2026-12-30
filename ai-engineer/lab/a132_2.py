# Purpose: DPO with five settings. What you want to see: the note disappears, everything else stays. And what it looks like when it goes wrong: both answers become unlikely, the form breaks.
import copy
from a132_1 import pairs, start, taste
from prefer import POOL, dpo
if __name__ == "__main__":
    m = start(); D, _ = pairs(m, POOL[:300]); print(f"{len(D)} pairs, 100 steps each\nlearning rate, β, held on | with a note | fields right | valid JSON | likelihood of the better / worse one (log)")
    t = taste(m); print(f"{'before':25} | {t['note']:11.0%} | {t['right']:12.0%} | {t['json']:10.0%} |")
    for lr, beta, hold in ((3e-6, .3, 0.), (1e-5, .3, 0.), (1e-4, .3, 0.), (1e-5, .05, 0.), (3e-5, .3, 1.)):
        seen = {}; k = dpo(copy.deepcopy(m), D, 100, lr, beta, hold=hold, watch=lambda i, d: seen.update(d)); t = taste(k); print(f"{lr:<9g} {beta:<6g} {'yes' if hold else 'no':8} | {t['note']:11.0%} | {t['right']:12.0%} | {t['json']:10.0%} | {seen['better']:+6.1f} / {seen['worse']:+6.1f}", flush=True)
