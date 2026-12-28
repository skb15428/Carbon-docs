# Purpose: plan, apply, state: the three words, tried out on a miniature. The same command five times: at the beginning, once more, after a small change, after a large one, and after somebody has deleted something by hand.
import copy
from ground import Cloud, apply, plan, show
W = {"model_endpoint.chat": dict(gpus=2, region="mumbai", index="@search_index.docs", queue="@queue.ingest"), "search_index.docs": dict(dimensions=1024, copies=2, region="mumbai"), "queue.ingest": dict(deadline=600), "role.worker": dict(may="read docs, write index", store="@bucket.docs"), "bucket.docs": dict(encrypted=True)}
if __name__ == "__main__":
    C, S = Cloud(), {}
    def go(title, w): print(f"\n{title}\n{show(plan(w, S, C))}"); n = len(C.log); apply(w, S, C); return [i for a, i in C.log[n:]]
    order = go("1. for the first time", W); print("  order:", " → ".join(o.rsplit("-", 1)[0] for o in order), f"  ({C.clock:.0f} minutes)"); go("2. the same once more", W); w = copy.deepcopy(W); w["model_endpoint.chat"]["gpus"] = 4; go("3. two cards more", w); w["search_index.docs"]["dimensions"] = 512; go("4. another embedding model", w); C.delete(S["queue.ingest"]["id"]); go("5. somebody deleted the queue by hand", w); print("\nstate:", {k: v["id"] for k, v in S.items()})
