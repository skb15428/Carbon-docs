# Purpose: test and live from the same text. What differs, and what must never be shared? One mistake (a wrong name) is tried out twice: with a common memory for both environments, and with a separate one.
from ground import Cloud, apply, plan, show
def env(name, copies, gpus): return {f"bucket.docs-{name}": dict(encrypted=True), f"search_index.docs-{name}": dict(dimensions=1024, copies=copies), f"model_endpoint.chat-{name}": dict(gpus=gpus)}
if __name__ == "__main__":
    print("the same text, two sheets of values\n  test: copies 1, cards 1     live: copies 3, cards 4"); C, S = Cloud(), {}; apply({**env("test", 1, 1), **env("live", 3, 4)}, S, C); P = plan(env("test", 1, 1), S, C); print("\none memory for both. Somebody only wants to update test and leaves out live:"); print(show(P)); print(f"  → {sum(a == '-' for a, *_ in P)} things of the live system would be deleted")
    C1, C2, A, B = Cloud(), Cloud(), {}, {}; apply(env("test", 1, 1), A, C1); apply(env("live", 3, 4), B, C2); print("\ntwo accounts, two memories. The same command:"); print(" ", show(plan(env("test", 1, 1), A, C1)))
