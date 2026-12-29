# prefer.py: learning from “better” and “worse” (DPO) and from points (GRPO) with our small language model and the tickets. The start is the model after an ordinary fine-tune: every second ticket has a mistake, mostly in the order number. Used by page 132.
import json, math, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from tune import ASK, CTX, END, NEW, TEST, Net, dec, enc, keep, make, score, tuned
POOL = make(1400, 7)          # 1,400 new messages; whoever learns from points gets to see only the messages, not the right tickets
def start(): return keep("full-1600", tuned)
def logp(m, prompts, answers):          # how likely does the model think each answer is? One number per token, with a mask
    R = [(enc(p), list(a) + [END]) for p, a in zip(prompts, answers)]; n = min(CTX, max(len(p) + len(a) for p, a in R)); x, on = torch.full((len(R), n), END), torch.zeros(len(R), n - 1)
    for i, (p, a) in enumerate(R): t = (p + a)[:n]; x[i, :len(t)] = torch.tensor(t); on[i, len(p) - 1:len(t) - 1] = 1
    z = m(x)[:, :-1].log_softmax(-1); return z.gather(2, x[:, 1:, None])[..., 0] * on, on
def parts(text):
    try: d = json.loads(text)
    except ValueError: return {}
    return d if isinstance(d, dict) else {}
def right(text, gold): d, t = parts(text), json.loads(gold); return sum(d.get(k) == v for k, v in t.items()) / len(t)
def samples(m, P, k=6, temp=1., seed=0, size=96):          # k attempts per message: list of (tokens)
    Q = [ASK(q) for q, _ in P for _ in range(k)]; W = [w for i in range(0, len(Q), size) for w in m.write(Q[i:i + size], temp=temp, seed=seed + i, ids=True)]; return [W[i * k:(i + 1) * k] for i in range(len(P))]
def pairs(m, P, k=6, seed=0):          # better one: all the fields right; worse one: the attempt with the fewest mistakes that's still wrong
    out = []
    for (q, a), W in zip(P, samples(m, P, k, seed=seed)):
        s = [right(dec(w), a) for w in W]; good, bad = [w for w, x in zip(W, s) if x == 1], [(x, w) for w, x in zip(W, s) if x < 1]
        if good and bad: out.append((ASK(q), good[0], max(bad, key=lambda t: t[0])[1]))
    return out
def dpo(m, D, steps=150, lr=1e-4, beta=.1, B=12, seed=0, watch=None, hold=0.):          # hold: how strongly the better answer is held on to as well (an ordinary loss on it)
    ref = [torch.tensor([float(v) for i in range(0, len(D), 32) for v in logp(m, [d[0] for d in D[i:i + 32]], [d[j] for d in D[i:i + 32]])[0].sum(1).detach()]) for j in (1, 2)]; [p.requires_grad_(True) for p in m.parameters()]; o = torch.optim.AdamW(m.parameters(), lr); r = np.random.default_rng(seed)
    for i in range(steps):
        ix = r.integers(0, len(D), B); b = [D[j] for j in ix]; l, on = logp(m, [d[0] for d in b] * 2, [d[1] for d in b] + [d[2] for d in b]); l, n = l.sum(1), on.sum(1); w, v = l[:B], l[B:]; gw, gv = w - ref[0][ix], v - ref[1][ix]          # how far have the better and the worse one moved from the start?
        loss = -F.logsigmoid(beta * (gw - gv)).mean() - hold * w.sum() / n[:B].sum(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step(); o.zero_grad(); watch and (i % 25 == 0 or i == steps - 1) and watch(i, dict(loss=float(loss.detach()), better=float(gw.mean().detach()), worse=float(gv.mean().detach()), won=float((gw > gv).float().mean())))
    return m
def grpo(m, P, reward, steps=80, lr=1e-4, B=8, G=8, temp=1., seed=0, watch=None):          # reward(message, text) → points; several attempts per message, better than the group's average = more of it
    [p.requires_grad_(True) for p in m.parameters()]; o = torch.optim.AdamW(m.parameters(), lr); r = np.random.default_rng(seed)
    for i in range(steps):
        b = [P[j] for j in r.integers(0, len(P), B)]; S = samples(m, b, G, temp, seed=seed + 1000 * i); R = torch.tensor([[reward(q, dec(w)) for w in W] for (q, _), W in zip(b, S)]); a = ((R - R.mean(1, keepdim=True)) / (R.std(1, keepdim=True) + 1e-4)).flatten(); a = a * (R.std(1, keepdim=True).expand_as(R).flatten() > 1e-6)
        l, on = logp(m, [ASK(q) for q, _ in b for _ in range(G)], [w for W in S for w in W]); loss = -(a * (l.sum(1) / on.sum(1))).mean(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step(); o.zero_grad(); watch and (i % 20 == 0 or i == steps - 1) and watch(i, float(R.mean()), S, b)
    return m
