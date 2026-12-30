# Purpose: from an answer back to the data. A refused customer asks why; and another one wants to be deleted: which models have seen him? Four small tables, linked by numbers, and two questions that go through them in opposite directions.
PRED = {"p-88121": dict(customer="C-771", when="2026-11-04 10:12", model="comes-back:7", out="refused", score=.31)}
MODEL = {"comes-back:6": dict(run="r-402", approved="Meera, 12 Aug"), "comes-back:7": dict(run="r-431", approved="Meera, 2 Oct"), "discount:3": dict(run="r-399", approved="Ravi, 30 Jul")}
RUN = {"r-399": dict(data="d-0702", code="a81f0c2", settings="depth 4"), "r-402": dict(data="d-0801", code="3f9c2ab", settings="depth 3"), "r-431": dict(data="d-0930", code="77be410", settings="depth 3")}
DATA = {"d-0702": dict(sources=["orders 1 Jan–30 Jun"], rows=48_211, people={"C-104", "C-771"}), "d-0801": dict(sources=["orders 1 Feb–31 Jul", "calls"], rows=51_020, people={"C-104", "C-532"}), "d-0930": dict(sources=["orders 1 Apr–30 Sep", "calls"], rows=60_944, people={"C-771", "C-532"})}
def back(p): a = PRED[p]; m = MODEL[a["model"]]; r = RUN[m["run"]]; return [(p, f"{a['out']} ({a['score']}), {a['when']}"), (a["model"], "approved by " + m["approved"]), (m["run"], f"code {r['code']}, {r['settings']}"), (r["data"], f"{DATA[r['data']]['rows']:,} rows from " + " + ".join(DATA[r["data"]]["sources"]))]
def forward(person): D = [d for d, v in DATA.items() if person in v["people"]]; R = [r for r, v in RUN.items() if v["data"] in D]; return D, R, [m for m, v in MODEL.items() if v["run"] in R]
if __name__ == "__main__":
    print("“Why was I refused on 4 November?”"); [print("   " * i + f"└ {k}: {v}") for i, (k, v) in enumerate(back("p-88121"))]
    for c in ("C-104", "C-532"): D, R, M = forward(c); print(f"\n{c} wants to be deleted → data {D}, runs {R}, models {M}")
    print("\nboth questions take a second if every arrow was written down when it came into being. Afterwards nobody can find them any more")
