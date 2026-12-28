# Purpose: “GPU busy: 100%”. The display only says that SOMETHING was running at each look, not how much. Three jobs on a simulated card with 1,000 workers show the same 100%, and do 1%, 15% and 85% of what's possible. Which numbers are honest?
import numpy as np
WORKERS, PEAK = 1000, 1979e12
def run(workers, wait, launch=.0, sec=1.):          # each kernel: 1 ms of work for `workers` of 1,000 workers; wait: share of the time in which they wait for memory; launch: pause between two kernels in ms
    t, busy, done = 0., [], 0.
    while t < sec * 1000: busy.append((t, t + 1)); done += workers / WORKERS * (1 - wait); t += 1 + launch
    looks = np.arange(0, sec * 1000, 20); shown = np.mean([any(a <= x + 20 and b > x for a, b in busy[max(0, int(x / (1 + launch)) - 2):int((x + 20) / (1 + launch)) + 2]) for x in looks]); return shown, done / (sec * 1000), workers / WORKERS * (1 - .7 * wait) * .55 + .15
if __name__ == "__main__":
    print("job                                                | display “busy” | really used | power drawn"); J = {"10 workers of 1,000 calculate, the rest sleeps": (10, .0, 0), "a small kernel every 20 ms": (400, .2, 19), "writing with 1 user: all wait for the memory": (1000, .985, 0), "writing with 64 users": (1000, .45, 0), "reading long prompts": (1000, .15, 0)}
    for n, j in J.items(): a, b, c = run(*j); print(f"{n:50} | {a:14.0%} | {b:11.1%} | {min(1, c):.0%}")
    print("\nhonest numbers instead:"); tok, flop = 2400, 2 * 70e9; print(f"  from tokens: {tok:,} tokens/s × {flop / 1e9:.0f} billion calculations ÷ (8 cards × {PEAK / 1e12:,.0f} trillion) = {tok * flop / (8 * PEAK):.1%} of the calculating power\n  memory: tokens/s × bytes read per token ÷ bandwidth (for 1 user: {40 * 70e9 / (8 * 3.35e12):.0%} at 40 tokens/s with a 70 GB model on 8 cards)\n  and the one that counts: rupees per million tokens")
