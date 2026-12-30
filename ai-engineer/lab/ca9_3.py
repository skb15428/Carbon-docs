# Purpose: how sure is a field really? The recognition says “84”, but 84 of what? We compare with the truth, add our own checks (does the sum fit? date possible?), and set a limit per field so that of the fields that run through at most 1 in 200 is wrong.
import re, numpy as np
from papers import FIELDS, read
R = read(clean=True) + read(); R = [r for r in R if r[1] != "text"]; num = lambda s: float(s.replace(",", "")) if re.fullmatch(r"[\d,]+\.\d\d", s) else None
def checks(g):          # which fields are confirmed by a check?
    n, t, s = (num(g[k][0]) for k in ("net", "tax", "total")); fit = None not in (n, t, s) and abs(n + t - s) < .02 and abs(n * .18 - t) < .02; return dict(supplier=bool(g["supplier"][0]), number=bool(re.fullmatch(r"(INV|RE|B)-\d{5}", g["number"][0])), date=bool(re.fullmatch(r"[0-2]\d\.[01]\d\.2026", g["date"][0])), net=fit, tax=fit, total=fit)
if __name__ == "__main__":
    F = [(k, g[k][0] == t[k], g[k][1], checks(g)[k]) for t, _, g, _ in R for k in FIELDS]; print(f"{len(F)} fields from {len(R)} readings, {np.mean([ok for _, ok, *_ in F]):.0%} right\n\nthe recognition says | really right | with a passed check | without"); 
    for a, b in ((0, 30), (30, 60), (60, 80), (80, 90), (90, 101)): S = [f for f in F if a <= f[2] < b]; y, n = [f[1] for f in S if f[3]], [f[1] for f in S if not f[3]]; print(f"{a:3} to {min(b, 100):3} ({len(S):4}) {'':3} | {np.mean([f[1] for f in S]):12.1%} | {f'{np.mean(y):.1%} of {len(y)}' if y else '–':>19} | {f'{np.mean(n):.0%} of {len(n)}' if n else '–'}")
    def through(rule): S = [f for f in F if rule(f)]; return len(S) / len(F), 1 - np.mean([f[1] for f in S]), sum(not f[1] for f in S)
    print("\nwhat runs through without a person?         | share | wrong among them"); [print(f"{n:43} | {s:5.0%} | {w:.2%} ({k})") for n, r in {"everything over 60": lambda f: f[2] >= 60, "everything over 90": lambda f: f[2] >= 90, "check passed": lambda f: f[3], "check passed and over 30": lambda f: f[3] and f[2] >= 30}.items() for s, w, k in [through(r)]]
