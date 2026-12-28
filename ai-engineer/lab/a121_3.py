# Purpose: what's shorter better: the question or the answer? One token less to read against one token less to write, for a 70B model on 2 × H100 with 32 people, and measured with the tiny model on two processor cores.
from gpusim import GPU
def times(inp, out, people=32): g = GPU(); w = g.step(0, people, people * 1200); return .05 + inp * g.pt / g.flop + g.step(0, 1, inp), (out - 1) * w
if __name__ == "__main__":
    print("70B, 32 people     | first token | writing | altogether"); base = sum(times(6000, 300))
    for n, i, o in (("as it is: 6,000 in, 300 out", 6000, 300), ("half the question: 3,000", 3000, 300), ("half the answer: 150", 6000, 150), ("“at most 3 sentences”: 80", 6000, 80), ("a tenth of the question: 600", 600, 300)): a, b = times(i, o); print(f"{n:29} | {a:6.2f} s | {b:5.2f} s | {a + b:.2f} s ({(a + b) / base - 1:+.0%})")
    g = GPU(); print(f"\none written token takes as long as {g.step(0, 32, 32 * 1200) / (g.pt / g.flop):.0f} read ones; tiny model on 2 cores (measured on page 113): {263 / 27:.0f}")
