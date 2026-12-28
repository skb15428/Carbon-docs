# Purpose: a test and a live environment, clicked together by hand. How probable is it that they're the same? And what has drifted after three months, seen with a comparison in a second.
from ground import Cloud, plan, show
if __name__ == "__main__":
    print("settings | 1% forgotten or different each | 3% each"); [print(f"{n:8} | both the same: {.99 ** (2 * n):15.0%} | {.97 ** (2 * n):.0%}") for n in (10, 30, 100)]
    want = {"search_index.docs": dict(dimensions=1024, copies=2, public=False), "queue.ingest": dict(deadline=600, tries=3), "model_endpoint.chat": dict(gpus=2, max_tokens=4096, public=False)}; C = Cloud(); S = {k: dict(id=C.create(k.split(".")[0], v), props=dict(v)) for k, v in want.items()}
    C.change(S["search_index.docs"]["id"], dict(dimensions=1024, copies=1, public=True)); C.change(S["queue.ingest"]["id"], dict(deadline=30, tries=3))          # three months of “only quickly by hand”
    print("\nwritten down and reality after three months:"); print(show(plan(want, S, C)))
