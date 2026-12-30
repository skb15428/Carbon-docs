# Purpose: the training's 15% slower than yesterday. One of 512 servers is lame, but all of them look equally slow, because they wait for each other. How do you find it? And the really nasty case: a card that isn't slow but calculates wrongly now and then.
import random, statistics as st, warnings
import numpy as np
warnings.filterwarnings("ignore")
def rounds(n=512, lame=137, how=1.18, k=30, seed=0):          # for each server: time it's calculated itself, and time it's waited for the others
    r = random.Random(seed); own = [[r.gauss(1, .015) * (how if s == lame else 1) for s in range(n)] for _ in range(k)]; return own, [[max(w) + .1 for _ in w] for w in own]
def suspects(own, z=6.): M = [st.median(w[s] for w in own) for s in range(len(own[0]))]; m = st.median(M); mad = st.median(abs(x - m) for x in M) * 1.48; return [s for s, x in enumerate(M) if (x - m) / mad > z]          # not above a fixed limit but far away from what's usual
def halves(n, bad, test=lambda S, bad: any(b in S for b in bad)):          # test half of them, then half of the half …
    todo, out, tests = [list(range(n))], [], 0
    while todo:
        S = todo.pop(); tests += 1
        if not test(S, bad): continue
        if len(S) == 1: out.append(S[0]); continue
        todo += [S[:len(S) // 2], S[len(S) // 2:]]
    return sorted(out), tests
def flips(tries=300, n=192, seed=0):          # a bit flips in the result of a matrix multiplication. Row sums give it away: (A·B)·1 has to be the same as A·(B·1), and that costs next to nothing
    r = np.random.default_rng(seed); big = caught = small = 0; false = 0; one = np.ones(n, np.float32)
    for _ in range(tries):
        A, B = (r.standard_normal((n, n)).astype(np.float32) for _ in "ab"); C = A @ B; should = A @ (B @ one); limit = 2e-3 * np.abs(C).sum(1).max() / n ** .5; false += np.abs(C @ one - should).max() > limit
        i, j, bit = r.integers(n), r.integers(n), r.integers(32); x = C[i, j].copy(); C[i, j] = np.array(x.view(np.uint32) ^ np.uint32(1 << int(bit)), np.uint32).view(np.float32); bad = not abs(C[i, j] - x) < .5; d = np.abs(C @ one - should).max(); hit = not d <= limit; big += bad; caught += bad and hit; small += not bad and not hit
    return big, caught, tries - big, small, false
if __name__ == "__main__":
    own, seen = rounds(); print(f"512 servers, one round\nwhat everybody reports as “round time”: smallest {min(seen[0]):.2f} s, largest {max(seen[0]):.2f} s → all alike, nothing to see\nonly the calculating, without the waiting: server 137 {st.median(w[137] for w in own):.2f} s, the middle one {st.median(own[0]):.2f} s"); print("suspicious after 30 rounds:", suspects(own), "| with a healthy cluster:", suspects(rounds(lame=-1, seed=5)[0]))
    f = sum(suspects(rounds(how=h, seed=s)[0]) == [137] for h in (1.18, 1.06, 1.03) for s in range(4)); print("found in", f, "of 12 tries (18, 6 and 3% slower)")
    print("\nif it's only visible when many work together: halving finds", *halves(512, {137}), "tests instead of 512 | with two bad ones", *halves(512, {137, 400}), "tests")
    r = random.Random(0); L = [r.gauss(2.1, .004) for _ in range(60)]; L[41] = 2.31; m, s = st.median(L[:40]), st.pstdev(L[:40]); print(f"\nloss jumps in round 41: {(L[41] - m) / s:.0f} times the usual wobble → go back to round 40, calculate it again on other servers: the same jump = the data; another number = a card")
    b, c, k, s, f = flips(); print(f"\na bit flips in the result, 300 times: in {b} cases the number is off by more than 0.5, {c} of these are caught by the row sums; false alarms without a flip: {f}. Extra work: 3 × 192² instead of 192³ = {3 / 192:.1%}")
