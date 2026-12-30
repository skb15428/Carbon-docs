# Purpose: five teams, five gateways, five ways to test prompts. Freedom is quick at the beginning. What does it cost after a year, and what does a paved road cost that nobody has to take but nearly everybody wants to?
TEAMS, DAY = 5, 12_000          # ₹ per engineer's day
JOBS = {"gateway: keys, limits, costs": (18, 2.0), "traces and dashboards": (12, 1.2), "evals in the pipeline": (15, 1.5), "guards for private data": (14, 1.5), "changing to a new model": (0, 9.0)}          # days to build it once; days per team and quarter to look after it
def own(quarters): return sum(TEAMS * (b + c * quarters) for b, c in JOBS.values()) * DAY
def road(quarters, uses=.8): on = TEAMS * uses; return sum(b * 1.6 + c * 1.5 * quarters + on * (1.5 + .25 * c * quarters) + (TEAMS - on) * (b + c * quarters) for b, c in JOBS.values()) * DAY          # built once, more carefully (× 1.6); joining costs a team 1.5 days per part, then a quarter of the care
if __name__ == "__main__":
    print("quarter | everybody his own | one road, 4 of 5 teams on it"); [print(f"{q:7} | ₹{own(q) / 1e5:12.1f} lakh | ₹{road(q) / 1e5:.1f} lakh") for q in range(5)]
    print(f"\nafter a year: ₹{(own(4) - road(4)) / 1e5:.0f} lakh less. If only 1 of 5 teams uses it: ₹{(own(4) - road(4, .2)) / 1e5:+.0f} lakh"); print("so not “everybody has to”, but: the road has to be so good that people want it. The largest item is", max(JOBS, key=lambda k: JOBS[k][1]) + ": with one gateway it's one job instead of five")
