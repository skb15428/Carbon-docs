# Purpose: the guard reports: “stopped 780 today”. How many did it miss? It can't know. Three ways of finding out: send mystery shoppers, let a second, different guard look, or have people look at a sample. 100,000 messages, 1,000 of them bad, and we know the truth because we made them.
import random
def day(seed=0, bad=1000, n=100_000, a=.78, b=.60, alike=0.):          # alike: how far the two guards stumble over the same ones
    r = random.Random(seed); A, B = set(), set()
    for i in range(bad):
        hard = r.random(); x = r.random() < a if r.random() > alike else hard < a; y = r.random() < b if r.random() > alike else hard < b; x and A.add(i); y and B.add(i)
    return A, B
def two_guards(A, B): return len(A) * len(B) / max(1, len(A & B))          # like counting fish: mark some, catch again, how many carry a mark?
def shoppers(k=200, a=.78, easier=.0, seed=0): r = random.Random(seed); return sum(r.random() < min(1, a + easier) for _ in range(k)) / k
def by_hand(A, n=100_000, bad=1000, look=2000, seed=0): r = random.Random(seed); miss = bad - len(A); rest = n - len(A); found = sum(r.random() < miss / rest for _ in range(look)); return len(A) / (len(A) + found / look * rest)
if __name__ == "__main__":
    N = 500; show = lambda n, V, why="": print(f"{n:46}| {sum(V) / N:5.0%} | ±{(sum((v - sum(V) / N) ** 2 for v in V) / N) ** .5 * 196:.0f} | {why}")
    print("really the guard finds 78% of the bad ones\n\nway                                           | says  | points | "); show("the guard about itself", [1.] * N, "it only sees what it's stopped")
    show("200 mystery shoppers with new tricks", [shoppers(seed=s) for s in range(N)], "right, if they're like the real ones"); show("200 mystery shoppers with old, easy tricks", [shoppers(easier=.17, seed=s) for s in range(N)], "far too friendly"); show("people look at 2,000 let through", [by_hand(day(s)[0], seed=s) for s in range(N)], "honest, but the bad ones are so rare")
    f = lambda al: [len(A) / two_guards(A, B) for s in range(N) for A, B in [day(s, alike=al)]]; show("a second guard of quite another kind", f(0.), "costs nothing per message"); show("a second guard that's too similar", f(.6), "stumbles over the same ones")
    A, B = day(0); print(f"\nthe sum with the fish: guard 1 stops {len(A)}, guard 2 {len(B)}, both {len(A & B)} → of guard 2's {len(B)} guard 1 knew {len(A & B) / len(B):.0%}, so probably of all of them; bad in all: {two_guards(A, B):.0f} (really 1,000)")
