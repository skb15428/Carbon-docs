# Purpose: where does the time go between the last word of the customer and the first sound of the agent? A budget with typical values of fast services (assumed, with spread), 100,000 simulated turns. Then four ways to save.
import numpy as np
r = np.random.default_rng(0); N = 100000
PART = {"wait: has he finished?": (500, .02), "last words written down": (120, .35), "language model, first words": (350, .45), "first sentence complete": (120, .35), "voice, first sound": (130, .35), "network, there and back": (90, .40), "sound card and buffer": (60, .15)}          # median in milliseconds, spread
def draw(p): return {k: m * np.exp(r.normal(0, s, N)) for k, (m, s) in p.items()}
def show(name, t): print(f"{name:58} {np.median(t):6.0f} ms | {np.quantile(t, .95):6.0f} ms | {np.mean(t < 1000):4.0%}")
if __name__ == "__main__":
    P = draw(PART); T = sum(P.values()); print("one turn, typical values:"); [print(f"  {k:30} {np.median(v):4.0f} ms  {'█' * int(np.median(v) / 20)}") for k, v in P.items()]
    print(f"\n{'':58} median    | slowest 5% | under 1 second"); show("everything one after the other", T); show("nothing streamed (whole answer 1,200 ms, whole voice 900)", T - P["first sentence complete"] - P["voice, first sound"] + 2100 * np.exp(r.normal(0, .3, N)))
    w = P["wait: has he finished?"]; short = T - w + 250; show("wait only 250 ms", short); early = T - np.minimum(w, P["last words written down"] + P["language model, first words"]); show("start thinking during the wait, throw away if he goes on", early)
    small = T - P["language model, first words"] * .5; show("model twice as fast", small); show("early start and fast model", T - P["language model, first words"] * .5 - np.minimum(w, P["last words written down"] + P["language model, first words"] * .5)); slow = r.random(N) < .3; tool = np.where(slow, 1500, 0); show("30% of the turns need a tool (1.5 s), silence", T + tool); show("… with “one moment, please” in between", T)
