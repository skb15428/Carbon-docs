# Purpose: four customers each want their own addition to the same model. One after the other the card reads the same big weights four times. Can they learn at the same time, in one group? Really trained, both ways: are the additions the same? And: where do 120 jobs a day find a card?
import random, time, torch, torch.nn.functional as F
from adapters import CUST, Multi, base, data, right
from spec import batches
def learn(who, steps=80):          # who: customers trained together in one model with several places
    torch.manual_seed(5); M = Multi(base(), 4); P = [q for p in M.P for q in (p.A, p.B)]; [q.requires_grad_(False) for q in M.m.parameters()]; [q.requires_grad_(True) for q in P]; o = torch.optim.AdamW(P, 5e-3, weight_decay=0.); D = {c: list(batches(data(c), steps, 8, 1)) for c in who}; t = time.time()
    for i in range(steps):
        X = torch.cat([D[c][i][:, :65] for c in who]); W = [CUST.index(c) for c in who for _ in range(8)]; z = M(X[:, :-1], W); l = F.cross_entropy(z.flatten(0, 1), X[:, 1:].flatten(), reduction="none").view(len(who), -1).mean(1).sum(); l.backward()          # the sum of each customer's own mean: nobody changes anybody else's steps
        o.step(); o.zero_grad()
    return M, time.time() - t
def day(shared, seed=0, cards=40, own=10, jobs=120, days=6):          # hours; serving needs more by day, jobs mostly come during office hours
    r = random.Random(seed); need = lambda h: 14 + 18 * max(0., 1 - abs((h % 24) - 14) / 7) ** .7; Q = sorted((d * 24 + min(23.9, max(0, r.gauss(13, 4))), r.lognormvariate(.2, .9)) for d in range(days) for _ in range(jobs)); run, wait, W, h, busy = [], [], [], 0., 0.
    while Q or run or wait:
        while Q and Q[0][0] <= h: a, l = Q.pop(0); wait.append([a, l])
        free = int(cards - need(h) - 2) if shared else own
        while len(run) > free: j = min(run, key=lambda j: j[2]); run.remove(j); wait.insert(0, [j[0], j[1] + .05, 1])          # serving needs its card back: saved, goes on later (3 minutes lost)
        while wait and len(run) < free: j = wait.pop(0); len(j) == 2 and W.append(h - j[0]); run.append([j[0], j[1], h])
        for j in run: j[1] -= .1
        busy += len(run) * .1; run = [j for j in run if j[1] > 0]; h += .1
    W.sort(); return W[len(W) // 2], W[int(.95 * len(W))]
if __name__ == "__main__":
    A = {c: learn([c]) for c in CUST}; T, t = learn(CUST); one = sum(x[1] for x in A.values()); print(f"four customers one after the other: {one:.0f} s | all four in one group: {t:.0f} s\n\ncustomer | right without | on its own | in the group | largest difference between the two additions")
    for i, c in enumerate(CUST): d = max(float((p.B[i] - q.B[i]).detach().abs().max()) for p, q in zip(A[c][0].P, T.P)); print(f"{c:8} | {right(T, -1, c):13.0%} | {right(A[c][0], i, c):10.0%} | {right(T, i, c):12.0%} | {d:.5f}")
    print("\n120 jobs a day, serving needs 14 cards at night, 32 at noon\nway                                   | cards in all | half wait | 95% wait"); a, b = day(False), day(True); print(f"10 cards only for training, 34 to serve | {44:12} | {a[0]:7.1f} h | {a[1]:.1f} h\none pot of 40, training fills the gaps  | {40:12} | {b[0]:7.1f} h | {b[1]:.1f} h")
