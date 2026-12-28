# Purpose: 500 customers with additions, but only a few places for them on the card. If all the places are taken by people who are just writing, the next one has to wait, however empty the server is. How many places are right? 70B model, 4 questions per second, an answer takes 8 seconds.
import heapq, numpy as np
from collections import OrderedDict
def play(slots, rate=4., stay=8., n=20000, customers=500, load=.05, a=1.1, seed=0):          # load: seconds to bring an addition from normal memory onto the card
    r = np.random.default_rng(seed); p = 1 / np.arange(1, customers + 1) ** a; C = r.choice(customers, n, p=p / p.sum()); T = np.cumsum(r.exponential(1 / rate, n)); S = r.exponential(stay, n); on, use, end, wait, W, new = OrderedDict(), {}, [], [], [], 0
    def start(t, i):
        nonlocal new
        c = C[i]
        if c not in on:
            if len(on) >= slots:
                old = next((k for k in on if not use.get(k)), None)          # the one that hasn't been used for longest and that nobody needs at the moment
                if old is None: return False
                on.pop(old)
            on[c] = 1; new += 1; W.append(t - T[i] + load)
        else: W.append(t - T[i])
        on.move_to_end(c); use[c] = use.get(c, 0) + 1; heapq.heappush(end, (t + S[i], c)); return True
    def free(until):
        while end and end[0][0] <= until:
            t, c = heapq.heappop(end); use[c] -= 1
            while wait and start(t, wait[0]): wait.pop(0)
    for i in range(n): free(T[i]); (wait or not start(T[i], i)) and wait.append(i)
    free(1e18); return np.array(W), new / n
if __name__ == "__main__":
    from a116_1 import lora
    mb = lora(8192, 28672, 1024, 80); print(f"500 customers (few large, many small), about 32 people writing at the same time; one addition takes {mb:.0f} MB\nplaces on the card | room for that | addition has to be fetched | wait: middle | slowest 5%")
    for s in (8, 16, 24, 32, 64, 128): w, new = play(s); print(f"{s:18} | {s * mb / 1000:10.1f} GB | {new:25.0%} | " + (f"{np.median(w):10.2f} s | {np.quantile(w, .95):8.2f} s" if np.median(w) < 60 else "the queue grows without end"))
