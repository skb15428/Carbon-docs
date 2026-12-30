# Purpose: solution to the exercise: a small foreman for several agents. Tasks with dependencies, a few at the same time, everything on a board with versions, a watchman for circles, a second attempt with a hint, and a trace.
import threading, time
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
class Stuck(Exception): pass
class Foreman:
    def __init__(s, agents, hands=4, tries=2, rounds=8): s.agents, s.hands, s.tries, s.rounds, s.board, s.trace = agents, hands, tries, rounds, {}, []
    def work(s, name, who, needs):          # an agent's a generator: every yield is a sign of life with its state, the return value's the result
        hint = None
        for k in range(s.tries):
            t, seen = time.perf_counter(), {}
            try:
                g = s.agents[who](name, {n: s.board[n] for n in needs}, hint)
                try:
                    for _ in range(10_000):
                        x = next(g); seen[x] = seen.get(x, 0) + 1
                        if seen[x] >= 3 or len(seen) > s.rounds: raise Stuck(f"the same state three times: {x}" if seen[x] >= 3 else "too many rounds")
                except StopIteration as e: s.trace.append((name, who, k + 1, "done", tuple(needs), t, time.perf_counter())); return e.value
            except Exception as e: s.trace.append((name, who, k + 1, str(e), tuple(needs), t, time.perf_counter())); hint = f"attempt {k + 1} failed: {e}"
        raise Stuck(name)
    def run(s, tasks):          # {name: (agent, [needs …])} → board; whatever hangs on something that failed isn't started
        left, on, bad = dict(tasks), {}, set()
        with ThreadPoolExecutor(s.hands) as P:
            while left or on:
                for n in [n for n, (_, d) in left.items() if set(d) & bad]: bad.add(n); left.pop(n)
                for n in [n for n, (_, d) in left.items() if all(x in s.board for x in d)][:s.hands - len(on)]: w, d = left.pop(n); on[P.submit(s.work, n, w, d)] = n
                if not on:
                    if left: raise ValueError(f"waiting for each other: {sorted(left)}")
                    break
                for f in wait(on, return_when=FIRST_COMPLETED)[0]:
                    n = on.pop(f)
                    try: s.board[n] = f.result()
                    except Stuck: bad.add(n)
        return s.board, bad
if __name__ == "__main__":
    def looker(name, got, hint):
        for i in range(3): time.sleep(.01); yield f"page {i}"
        return f"price of {name}: {sum(map(ord, name)) % 90 + 10}"
    def dizzy(name, got, hint):          # goes round in circles until it's told so
        while not hint: time.sleep(.002); yield "searching again"
        yield "another way"; return f"price of {name}: 42"
    def lost(name, got, hint):
        while True: yield "?"
    def writer(name, got, hint): yield "write"; return " | ".join(got[k] for k in sorted(got))
    F = Foreman(dict(looker=looker, dizzy=dizzy, lost=lost, writer=writer)); t = time.perf_counter(); S = [f"s{i}" for i in range(8)]; B, bad = F.run({**{n: ("looker", []) for n in S}, "s9": ("dizzy", []), "report": ("writer", S + ["s9"])}); t = time.perf_counter() - t
    print(f"{len(B)} results in {t * 1000:.0f} ms, one after the other it would be over 240\nreport:", B["report"][:58], "…"); print("trace of s9:", [(e[2], e[3]) for e in F.trace if e[0] == "s9"]); assert t < .2 and not bad and B["s9"].endswith("42")
    F = Foreman(dict(looker=looker, lost=lost, writer=writer)); B, bad = F.run({"a": ("looker", []), "b": ("lost", []), "c": ("writer", ["a", "b"]), "d": ("writer", ["a"])}); assert bad == {"b", "c"} and "d" in B, "what hangs on b isn't started, the rest is"
    try: F.run({"x": ("writer", ["y"]), "y": ("writer", ["x"])}); assert False
    except ValueError as e: print(e)
    print("everything right")
