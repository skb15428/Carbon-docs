# Purpose: what does a merged pull request cost? Every round reads the whole conversation again, so it isn't the number of rounds that counts but its square. And then a person has to read the result. Four ways of running it.
IN, CACHED, OUT = 270e-6, 27e-6, 1350e-6          # ₹ per token of a strong model ($3, $0.30, $15 per million)
def run(rounds, first=12_000, per=2_600, out=450, cache=.92, trim=None):
    c = t = 0
    for i in range(rounds): size = first + (i * per if trim is None else min(i * per, trim)); c += size * (cache * CACHED + (1 - cache) * IN) + out * OUT; t += size + out
    return c, t
def merged(price, ok, review=12., wrong=9., wage=25.): return (price + review * wage) / ok + (1 - ok) / ok * wrong * wage          # everything per pull request that's really merged; minutes × ₹ a minute
if __name__ == "__main__":
    print("way                                  | tokens    | ₹ for the model | solved | ₹ per merged one, with people"); W = {"60 rounds, no cache": (run(60, cache=0), .62), "60 rounds, cache": (run(60), .62), "60 rounds, cache, old outputs cleared": (run(60, trim=60_000), .64), "+ plan checked by a person first": (run(45, trim=60_000), .81)}
    for n, ((c, t), ok) in W.items(): print(f"{n:36} | {t:9,} | {c:15,.0f} | {ok:6.0%} | {merged(c, ok) + (75 / ok if 'plan' in n else 0):,.0f}")
    print(f"\nby hand: 3 hours = ₹{180 * 25:,}. The model's share of the last way: {run(45, trim=60_000)[0] / merged(run(45, trim=60_000)[0], .81):.0%}. The person who reads it is the dear part")
