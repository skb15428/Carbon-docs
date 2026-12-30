# Purpose: eight weeks, four ways to the goal, nobody knows which one works. Stay with the first one until it works? Or give each one two weeks, look, and go on only with what's moving?
import numpy as np
WAYS = {"better search": (.55, 2.5), "prompt and examples": (.40, 1.5), "fine-tuning": (.45, 5.), "larger model": (.30, .5)}          # chance that it works at all; weeks until it's finished if it does
def play(kind, n=200_000, seed=0, weeks=8., box=2.):
    r = np.random.default_rng(seed); P, W = map(np.array, zip(*WAYS.values())); ok = r.random((n, 4)) < P; need = W * r.lognormal(0, .4, (n, 4)); sign = np.where(ok, r.random((n, 4)) < .85, r.random((n, 4)) < .15); left = np.full(n, weeks); done = np.zeros(n, bool)          # sign: after two weeks you see whether something's moving (right in 85%)
    for i in ((0, 1, 2, 3) if kind != "cheap first" else (3, 1, 0, 2)):
        full = np.where(ok[:, i], need[:, i], weeks); first = np.minimum(need[:, i], box) if kind != "stay" else full; go = ~done & (left > 0); quick = go & ok[:, i] & (need[:, i] <= np.minimum(box, left)) if kind != "stay" else go & ok[:, i] & (need[:, i] <= left)
        spend = np.where(quick, need[:, i], np.minimum(left, box if kind != "stay" else full)); more = go & ~quick & sign[:, i] & (kind != "stay"); left = np.where(go, left - spend, left); rest = need[:, i] - box; fin = more & ok[:, i] & (rest <= left); left = np.where(more, left - np.where(ok[:, i], np.minimum(rest, left), np.minimum(1.5, left)), left); done |= quick | fin
    return done.mean(), (weeks - left)[done].mean()
if __name__ == "__main__":
    print("how you work                                      | goal reached in 8 weeks | on average after"); [print(f"{n:49} | {p:23.0%} | {w:.1f} weeks") for n, (p, w) in (("stay with the first idea until it works", play("stay")), ("two weeks each, then look", play("box")), ("two weeks each, the quick ones first", play("cheap first")))]
    print("\na box: a question, an end date, and what we'll do for which result. “We'll look into fine-tuning” isn't one")
