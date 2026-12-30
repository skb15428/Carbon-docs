# Purpose: every run gets a room of its own, and nobody wants to wait two seconds for it. Really measured: start a Python with its tools from nothing, or copy one that's already standing there with everything loaded. And then: how many rooms do you keep ready?
import heapq, os, random, subprocess, sys, time
LOAD = "import numpy, pandas, sklearn.linear_model, requests"
def cold(): t = time.perf_counter(); subprocess.run([sys.executable, "-c", LOAD + "; print('ready')"], capture_output=True); return time.perf_counter() - t
class Mould:          # a process that has loaded everything and waits; every room is a copy of it (fork: memory's only really copied when somebody writes)
    def __init__(s): s.p = subprocess.Popen([sys.executable, "-c", LOAD + "\nimport os, sys\nprint('up', flush=True)\nfor line in sys.stdin:\n    r = os.fork()\n    if r == 0: print('ready', flush=True); os._exit(0)\n    os.waitpid(r, 0)"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True); s.p.stdout.readline()
    def room(s): t = time.perf_counter(); s.p.stdin.write("x\n"); s.p.stdin.flush(); s.p.stdout.readline(); return time.perf_counter() - t
def ready(warm, start=1.8, rate=4., secs=20_000, seed=0):          # `warm` rooms stand ready; each one taken is ordered anew and needs `start` seconds
    r = random.Random(seed); t, R, wait = 0., [0.] * warm, []          # R: when is each room ready?
    while t < secs:
        t += r.expovariate(rate * (5 if t % 600 < 20 else 1))          # every ten minutes a small rush
        if not warm: wait.append(start); continue
        wait.append(max(0., heapq.heappop(R) - t)); heapq.heappush(R, t + start)
    return sum(w > .05 for w in wait) / len(wait), sorted(wait)[int(.99 * len(wait))]
if __name__ == "__main__":
    a = sorted(cold() for _ in range(5))[2]; m = Mould(); b = sorted(m.room() for _ in range(200))[100]; m.p.kill(); print(f"from nothing, with four libraries: {a * 1000:.0f} ms\na copy of the prepared one:        {b * 1000:.2f} ms  ({a / b:,.0f} times as fast)")
    print("\n4 starts a second (20 in a rush), a new room of its own takes 1.8 s in the cloud\nready | have to wait | 1% wait longer than | ₹ a day for empty ones"); [print(f"{w:5} | {x:12.1%} | {y:16.2f} s | {w * 1.1 * 24:,.0f}") for w in (0, 5, 10, 20, 40, 60) for x, y in [ready(w)]]
