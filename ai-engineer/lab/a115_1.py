# Purpose: distribute questions in turn, one server after the other. With questions of the same size that's perfect. And if one in twenty is a hundred times as heavy? Four servers (70B on 2 × H100 each), simulated step by step, five minutes.
import numpy as np
from fleet import Req, fleet, in_turn, report
def traffic(rate, sec, heavy, seed=0):          # heavy: share of the requests with a long document (24,000 tokens) and a long answer
    r = np.random.default_rng(seed); T = np.sort(r.uniform(0, sec, int(rate * sec))); return [Req(t, 24000, 1000, tag="heavy") if h else Req(t, 240, 150, tag="light") for t, h in zip(T, r.random(len(T)) < heavy)]
def show(name, F, sec):
    R = [r for s in F for r in s.all]; L = report([r for r in R if r.tag == "light"], sec); heavy = [sum(r.tag == "heavy" for r in s.all) for s in F]; print(f"{name:30} | {L['ttft'] * 1000:7.0f} ms | {L['ttft95'] * 1000:10,.0f} ms | {L['ok']:7.0%} | {[len(s.all) for s in F]} | {heavy}")
if __name__ == "__main__":
    print("four servers, in turn; times of the light questions\n                               | first token: middle | slowest 5% | in time | requests per server | of which heavy")
    show("all the same (16 per second)", fleet(traffic(16, 300, 0), 4, in_turn()), 300); show("1 in 20 is heavy (9 per second)", fleet(traffic(9, 300, .05), 4, in_turn()), 300)
    print(f"\nlight: 240 tokens in, 150 out: 240 + 8 × 150 = {240 + 8 * 150:,} units of work\nheavy: 24,000 in, 1,000 out: 24,000 + 8 × 1,000 = {24000 + 8000:,}, {32000 / 1440:.0f} times as much, {24000 / 240:.0f} times as much to read, {25000 / 390:.0f} times the room for notes")
