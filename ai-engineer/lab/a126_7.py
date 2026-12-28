# Purpose: a change was bad. Undo it: go back to yesterday's text and apply again. What comes back, and what doesn't? Three attempts: a setting, an index with a million entries, and the same with protection and a second one beside it.
import copy
from ground import Cloud, apply, plan, show
W = {"search_index.docs": dict(dimensions=1024, copies=2), "app.chat": dict(max_tokens=1000, index="@search_index.docs")}
if __name__ == "__main__":
    def new(): C, S = Cloud(), {}; apply(W, S, C); C.things[S["search_index.docs"]["id"]]["data"] = 1_000_000; return C, S
    data = lambda C, S: C.things[S["search_index.docs"]["id"]]["data"]
    C, S = new(); w = copy.deepcopy(W); w["app.chat"]["max_tokens"] = 50; apply(w, S, C); apply(W, S, C); print("1. a wrong setting: back to yesterday's text →", show(plan(W, S, C)))
    C, S = new(); w = copy.deepcopy(W); w["search_index.docs"]["dimensions"] = 512; print("2. another size of the vectors:\n" + show(plan(w, S, C))); apply(w, S, C); a = data(C, S); apply(W, S, C); print(f"   entries: 1,000,000 → {a:,} → after going back {data(C, S):,}. The text is back, the data isn't")
    C, S = new(); p = copy.deepcopy(W); p["search_index.docs"]["keep"] = True; apply(p, S, C)
    try: q = copy.deepcopy(p); q["search_index.docs"]["dimensions"] = 512; apply(q, S, C)
    except RuntimeError as e: print("3. with protection:", e)
    q = copy.deepcopy(p); q["search_index.docs-v2"] = dict(dimensions=512, copies=2); apply(q, S, C); C.things[S["search_index.docs-v2"]["id"]]["data"] = 1_000_000; q["app.chat"]["index"] = "@search_index.docs-v2"; print("   a new one beside it, filled, then switched over:\n" + show(plan(q, S, C))); apply(q, S, C); q["app.chat"]["index"] = "@search_index.docs"; P = plan(q, S, C); apply(q, S, C); print(f"   going back: one line, entries still {data(C, S):,}")
