# Purpose: how many cards for that? From one server's measured limit (goodput!) to the number of servers, with a reserve for failure and for updates. Tried out in the simulation: what happens to people if one server too few is standing there, or if one dies?
from gpusim import report, run, work
from math import ceil
def limit(ok=.95):          # how many people per second does one server manage, so that 95% are served in time?
    a, b = 1., 8.
    for _ in range(6): m = (a + b) / 2; q = [report(run(work(m, 200, s), until=260)) for s in (0, 1)]; good = sum(x["ok"] * x["n"] / x["all"] for x in q) / 2; a, b = (m, b) if good >= ok else (a, m)
    return a
if __name__ == "__main__":
    L = limit(); top = 8.7; print(f"one server (2 × H100, 70B model) manages {L:.1f} people per second with 95% in time\nbusiest minute: {top} per second → {top / L:.2f} → {ceil(top / L)} servers + 1 for failure and updates = {ceil(top / L) + 1} servers = {2 * (ceil(top / L) + 1)} cards\n\nservers running | people per second each | served in time")
    for k in (2, 3, 4): q = [report(run(work(top / k, 200, s), until=260)) for s in (0, 1, 2)]; print(f"{k:15} | {top / k:22.1f} | {sum(x['ok'] * x['n'] / x['all'] for x in q) / 3:.0%}")
