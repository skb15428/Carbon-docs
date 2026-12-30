# Purpose: the report took nine minutes. Which of the 16 agents was it? Everybody writes his own log, and between them there are queues. If a number travels along on every slip it becomes one tree. And the tree says which part really held things up, and which one it's no use speeding up.
import random, threading, queue, time
class Trace:
    def __init__(s): s.S, s.lock = [], threading.Lock()
    def span(s, name, parent, a, b, why=()): 
        with s.lock: s.S.append(dict(id=len(s.S), name=name, parent=parent, start=a, end=b, waits_for=list(why))); return len(s.S) - 1
def report(seed=1, carry=True, faster=None):          # times in seconds; carry: does the number travel along on the slip? faster: this one takes half as long
    r = random.Random(seed); T = Trace(); f = lambda n, s: s * (.5 if faster == n else 1); root = T.span("report", None, 0, 0); p = T.span("planner", root, 0, f("planner", 22)); W, free = [], [22 if faster != "planner" else 11] * 5
    for i in range(12): d = f(f"worker {i + 1}", r.uniform(35, 70) if i != 7 else 210); k = min(range(5), key=lambda j: free[j]); a = free[k]; free[k] = a + d; W.append(T.span(f"worker {i + 1}", root if carry else None, a, a + d, [p]))
    e = max(T.S[w]["end"] for w in W); c = T.span("checker", root if carry else None, e, e + f("checker", 95), W); w = T.span("writer", root if carry else None, T.S[c]["end"], T.S[c]["end"] + f("writer", 40), [c]); T.S[root]["end"] = T.S[w]["end"]; return T
def critical(T):          # from the end backwards: who was the last one everybody was waiting for?
    s = max((x for x in T.S if x["parent"] is not None or x["name"] == "writer"), key=lambda x: x["end"]); P = [s]
    while s["waits_for"]:
        s = max((T.S[i] for i in s["waits_for"]), key=lambda x: x["end"]); P.append(s)
        same = [x for x in T.S if abs(x["end"] - s["start"]) < 1e-9 and x["name"].startswith("worker")]          # was he himself waiting for a free place?
        if same and s["name"].startswith("worker"): P.append(same[0]); s = same[0]
    return P[::-1]
def through_queues():          # the real thing with threads: does the number arrive on the other side of the queue?
    Q, got = queue.Queue(), []; ctx = threading.local(); ctx.trace = "t-81"
    def worker():
        slip = Q.get(); got.append((getattr(ctx, "trace", None), slip.get("trace")))
    t = threading.Thread(target=worker); t.start(); Q.put({"task": "supplier 7", "trace": ctx.trace}); t.join(); return got[0]
if __name__ == "__main__":
    T = report(); R = T.S[0]; print(f"the whole report: {R['end']:.0f} s, all the work added up: {sum(x['end'] - x['start'] for x in T.S[1:]):.0f} s in {len(T.S) - 1} steps"); print("\nthe way that decides:"); [print(f"   {x['name']:10} {x['start']:4.0f} → {x['end']:4.0f} s  ({x['end'] - x['start']:3.0f} s)") for x in critical(T)]
    print("\nmake one of them twice as fast → the report's done after"); [print(f"   {n:10} {report(faster=n).S[0]['end']:4.0f} s  ({R['end'] - report(faster=n).S[0]['end']:+.0f} s saved)".replace("+", "")) for n in ("worker 3", "worker 8", "checker", "writer")]
    B = report(carry=False); print(f"\nwithout a number on the slip: {sum(x['parent'] is None for x in B.S)} trees instead of 1"); a, b = through_queues(); print(f"behind a real queue: what the thread knows by itself: {a} | what was on the slip: {b}")
