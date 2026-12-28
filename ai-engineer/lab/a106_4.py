# Purpose: long questions block short ones. 90% ask briefly, 10% bring a document. Who has to wait for whom? First come, first served; short ones first; and a lane of its own for each group.
import numpy as np
from gpusim import run, work
def people(rate, seed=0): return work(rate * .9, 200, seed, inp=300, out=150, spread=.5, tag="short") + work(rate * .1, 200, seed + 50, inp=12000, out=300, spread=.3, tag="long")
def show(n, R): S = {t: np.array([(r.first or 400) - r.t for r in R if r.tag == t]) for t in ("short", "long")}; print(f"{n:36} | {np.median(S['short']):6.2f} s, {np.quantile(S['short'], .95):6.2f} s | {np.median(S['long']):6.2f} s, {np.quantile(S['long'], .95):6.2f} s")
if __name__ == "__main__":
    print("4 people per second, every tenth brings about 12,000 tokens; time to the first token (middle, slowest 5%)\n" + f"{'':36} | short questions    | long questions")
    show("first come, first served, no portions", run(people(4), until=300)); show("+ read in portions of 512", run(people(4), chunk=512, until=300)); show("+ the shortest is read first", run(people(4), chunk=512, order=lambda r: r.left, until=300))
    A = people(4); a, b = [r for r in A if r.tag == "short"], [r for r in A if r.tag == "long"]; run(a, chunk=512, until=300); run(b, until=300); show("a server of its own for the long ones", a + b)
