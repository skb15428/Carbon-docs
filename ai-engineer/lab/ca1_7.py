# Purpose: solution to the exercise: the same estimate for any assistant, with a sentence that says what the limit is and which lever helps most.
from ca1_1 import fleet
def advise(**k):
    b = fleet(**k); lever = {"answers 20% shorter": dict(tout=k.get("tout", 400) * .8), "a model that writes 1.5 × as fast": dict(write=k.get("write", 1500) * 1.5), "cache 10 points better": dict(cached=min(.95, k.get("cached", .75) + .1)), "peak flattened by a tenth": dict(peak=k.get("peak", 2.) * .9)}
    best = min(lever, key=lambda n: fleet(**{**k, **lever[n]})["cards"]); limit = "memory" if b["memory"] > b["read"] + b["write"] else "writing" if b["write"] > b["read"] else "reading"
    return dict(cards=round(b["cards"]), limit=limit, lever=best, saves=1 - fleet(**{**k, **lever[best]})["cards"] / b["cards"])
if __name__ == "__main__":
    for n, k in {"everyday chat": {}, "chat over long documents": dict(people=2e6, each=4, tin=40_000, cached=.5, tout=500), "company, 20,000 people": dict(people=2e4, each=15, peak=4)}.items(): a = advise(**k); print(f"{n:26} {a['cards']:6,} cards, limit: {a['limit']}; best lever: {a['lever']} ({a['saves']:.0%} fewer)")
    assert advise()["limit"] == "writing" and advise(tin=40_000, cached=0)["limit"] == "reading" and fleet(people=1e8)["cards"] == 2 * fleet()["cards"]
