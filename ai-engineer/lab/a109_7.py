# Purpose: when does 4 bits not make anything faster? Fewer bits means less to fetch from memory: helps when writing for few people. But the card doesn't calculate with 4 bits; it unpacks them into 16-bit numbers first, and with those it's only half as fast as with FP8. Simulated for a 70B model on 2 × H100.
from gpusim import GPU, report, run, work
W = {"FP16": GPU(weights=141, flop=.99e15, room=0.1), "FP8": GPU(), "INT4": GPU(weights=38, flop=.99e15 * .9, room=102)}          # .9: unpacking costs a little
if __name__ == "__main__":
    print("one round, writing | " + " | ".join(f"{n:>9}" for n in W)); [print(f"  {n:3} people        | " + " | ".join(f"{g.step(0, n, n * 1200) * 1000:6.1f} ms" for g in W.values())) for n in (1, 16, 64, 128)]
    print("reading 4,000 tok  | " + " | ".join(f"{g.step(4000, 0, 0) * 1000:6.0f} ms" for g in W.values())); print("(FP16 doesn't leave any room for notes on 2 cards)\n\nin operation, people per second | FP8: per token, in time | INT4: per token, in time")
    for r in (.5, 2, 3, 4, 5): a, b = (report(run(work(r, 150, 5), g, chunk=2048, until=260), 150) for g in (W["FP8"], W["INT4"])); print(f"{r:31} | {a['tpot'] * 1000:14.0f} ms, {a['ok'] * a['n'] / a['all']:4.0%} | {b['tpot'] * 1000:15.0f} ms, {b['ok'] * b['n'] / b['all']:4.0%}")
