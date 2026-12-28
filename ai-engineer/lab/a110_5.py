# Purpose: when does guessing ahead slow things down? Every guess has to be checked, that costs calculating power. With one person it's lying idle anyway, with many it isn't. Rounds calculated for a 70B model on 2 × H100 with a draft model of 1.5 GB.
from gpusim import GPU
g = GPU(); D = GPU(weights=1.5, per_token=3e9, kv=.02, fixed=.0008)
def tokens(a, k): return (1 - a ** (k + 1)) / (1 - a) if a < 1 else k + 1          # tokens per round on average: each further one only counts if all before it were right; +1 from the large model itself
def pace(n, a, k): t = g.fixed + (g.w + n * 1.2 * g.kv) / g.bw + n * (k + 1) * g.pt / g.flop + sum(D.step(0, n, n * 1200) for _ in range(k)); return tokens(a, k) / t
if __name__ == "__main__":
    print("70% of the guesses are right, 4 guesses per round: on average", f"{tokens(.7, 4):.2f} tokens per round instead of 1\npeople | without, tokens/s each | with | faster by"); [print(f"{n:6} | {pace(n, .7, 0):22.0f} | {pace(n, .7, 4):4.0f} | {pace(n, .7, 4) / pace(n, .7, 0):.2f} ×") for n in (1, 16, 64, 128, 256)]
    print("\nhow good do the guesses have to be? Speed-up with 4 guesses\nright | " + " | ".join(f"{n:4} people" for n in (1, 32, 128, 256))); [print(f"{a:5.0%} | " + " | ".join(f"{pace(n, a, 4) / pace(n, a, 0):9.2f} ×" for n in (1, 32, 128, 256))) for a in (.2, .4, .6, .8, .95)]
