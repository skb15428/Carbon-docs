# Purpose: where do the guards belong? Five places in the path of a request, thirteen things that can go wrong. Which place sees what, and what's the smallest set of places that sees everything?
from itertools import combinations
PLACES = {"gateway (all apps)": {"card number typed in", "insults", "costs run away", "provider's down"}, "entrance of the app": {"card number typed in", "insults", "off topic", "trick in the question"}, "after the search": {"trick in a document", "document he may not see"}, "before a tool runs": {"wrong refund", "document he may not see", "data sent away"}, "exit of the app": {"invented number", "other people's data", "insults", "secret given away"}}
ALL = sorted(set().union(*PLACES.values()))
def missed(chosen): return [x for x in ALL if not any(x in PLACES[p] for p in chosen)]
def smallest(must=ALL): return next(c for k in range(1, len(PLACES) + 1) for c in combinations(PLACES, k) if not set(must) & set(missed(c)))
if __name__ == "__main__":
    print(f"{'what goes wrong':26} | " + " | ".join(p.split(" (")[0].replace(" of the app", "") for p in PLACES)); [print(f"{x:26} | " + " | ".join(("✓" if x in PLACES[p] else "·").center(len(p.split(" (")[0].replace(" of the app", ""))) for p in PLACES)) for x in ALL]
    print("\nonly entrance and exit, as most people build it. Not seen:", ", ".join(missed(["entrance of the app", "exit of the app"])))
    print("only the gateway. Not seen:", len(missed(["gateway (all apps)"])), "of", len(ALL)); S = smallest(); print(f"smallest set that sees everything: {len(S)} places:", ", ".join(S))
    D = [x for x in ALL if x in ("wrong refund", "data sent away", "other people's data", "secret given away", "document he may not see")]; print("for the five dear ones alone:", ", ".join(smallest(D)))
