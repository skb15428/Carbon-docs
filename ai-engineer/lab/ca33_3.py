# Purpose: 85,000 events a day. A language model that reads and judges a case costs ₹0.60; a person ₹150. How do you sieve so that the break-ins stay in it? First sieve: unusual events; second: put together what one computer does in six hours; then a language model; then a person.
import numpy as np
from soc import *
F = load(); k, p, a, t = F.X[:, 1].astype(int), F.X[:, 2].astype(int), F.X[:, 4].astype(int), F.X[:, 0]; W = np.where(t >= 7 * DAY)[0]; J = len(F.job)
def episodes(lim, hours=6):          # person × six hours: which unusual events of how many different kinds?
    B = defaultdict(list); [B[p[i], int(t[i] // (hours * H))].append(i) for i in W if F.odd[i] > lim]; return B
def points(I): best = {}; [best.__setitem__(k[i], max(best.get(k[i], 0), F.odd[i])) for i in I]; return sum(best.values()) + 2.5 * (len(best) - 1)          # the most unusual one of each KIND counts once: a hundred odd logins aren't a hundred times as bad
if __name__ == "__main__":
    print(f"{len(W) / 7:,.0f} events a day\n\nfirst sieve: more unusual than … bits | let through | of the break-in events | break-ins with ≥ 2 kinds left")
    for lim in (4, 6, 8, 10): m = F.odd[W] > lim; q = [len({k[i] for i in W[m] if a[i] == j}) for j in range(1, J + 1)]; print(f"{lim:37} | {m.mean():11.2%} | {(m & (a[W] > 0)).sum() / (a[W] > 0).sum():22.0%} | {sum(x >= 2 for x in q)} of {J}")
    B = episodes(6); E = sorted(B.values(), key=lambda I: -points(I)); real = lambda I: {a[i] for i in I if a[i]}; print(f"\nsecond sieve: put together per person and six hours: {len(E) / 7:,.0f} cases a day\ncases a day looked at | break-ins in them | of 100 cases are real | language model a day | the same with people")
    for n in (20, 60, 200, 600): X = E[:n * 7]; f = set().union(*map(real, X)); print(f"{n:21} | {len(f):11} of {J} | {100 * np.mean([bool(real(I)) for I in X]):21.1f} | ₹{n * .6:18,.0f} | ₹{n * 150:,.0f}")
    r = np.random.default_rng(0); hit, false = .92, .06; out = []          # assumption about the language model: recognises 92% of the real cases, takes 6% of the harmless ones for real
    for _ in range(200): X = [I for I in E[:200 * 7] if r.random() < (hit if real(I) else false)]; out.append((len(X) / 7, len(set().union(set(), *map(real, X))), np.mean([bool(real(I)) for I in X])))
    c, f, g = np.mean(out, 0); print(f"\nlanguage model reads 200 cases a day (assumption: 92% of the real ones recognised, 6% false alarms) → people get {c:.0f} a day, {f:.1f} of {J} break-ins in them, {100 * g:.0f} of 100 are real\nper day: ₹{200 * .6 + c * 150:,.0f} instead of ₹{200 * 150:,}. If the language model read every single event: ₹{len(W) / 7 * 60 / 1e6 * 80:,.0f} a day here, and it'd only see single events")
    missed = [j for j in range(1, J + 1) if j not in set().union(*map(real, E[:1400]))]; print("not among the 200:", [(F.job[j]["kind"], "quiet" if F.job[j]["quiet"] else "loud") for j in missed])
