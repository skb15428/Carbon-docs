# Purpose: trains a small search model with the contrastive loss: a question and its passage should move together, all others in the batch apart. The same without and with hard negatives (passages that share words but mean something else), and with shortened vectors (Matryoshka). Runs about a minute.
import random, torch, torch.nn as nn, torch.nn.functional as F
torch.set_num_threads(2); rng = random.Random(0); torch.manual_seed(0)
ACTS = {"return": "return send-back exchange", "track": "track locate whereabouts", "pay": "pay settle transfer", "cancel": "cancel call-off annul", "repair": "repair fix mend", "insure": "insure protect cover", "store": "store keep deposit", "rent": "rent hire lease"}      # three words with the same meaning
THINGS = [f"thing{i}" for i in range(150)]; FILL = "how do i the a my please can we you is this for with about".split(); P = [(a, t) for a in ACTS for t in THINGS]                       # a passage = one action with one thing
say = lambda p, which: " ".join(rng.sample([rng.choice([ACTS[p[0]].split()[k] for k in which]), p[1]] + rng.sample(FILL, 4), 6))
VOC = {w: i + 1 for i, w in enumerate(sorted({w for v in ACTS.values() for w in v.split()} | set(THINGS) | set(FILL)))}
ids = lambda ts: torch.tensor([[VOC[w] for w in t.split()] for t in ts])
class Encoder(nn.Module):
    def __init__(s, d=64): super().__init__(); s.e = nn.Embedding(len(VOC) + 1, d); s.w = nn.Linear(d, 1); s.f = nn.Sequential(nn.Linear(d, 128), nn.GELU(), nn.Linear(128, d))
    def forward(s, x): h = s.e(x); a = s.w(h).softmax(1); return s.f((a * h).sum(1))
docs = [say(p, (0,)) for p in P]; KNOWN = [i for i in range(len(P)) if i % 4]; NEW = [i for i in range(len(P)) if i % 4 == 0]                                                        # a quarter of the passages is never trained on
train_q = lambda i: say(P[i], (0, 1, 2)); test_q = [(say(P[i], (1, 2)), i) for i in NEW]                                                                              # test questions never use the word of the passage
def loss_of(q, d, T=.05): s = F.normalize(q, dim=-1) @ F.normalize(d, dim=-1).T / T; return F.cross_entropy(s, torch.arange(len(q)))                                             # which of the passages belongs to my question?
def train(hard, nested, steps=500):
    torch.manual_seed(0); m = Encoder(); o = torch.optim.AdamW(m.parameters(), 3e-3)
    for _ in range(steps):
        i = rng.sample(KNOWN, 32); neg = [rng.choice([j for j in range(k % 150, len(P), 150) if j != k]) for k in i] if hard else rng.sample(range(len(P)), 32)       # hard: same thing, other action
        q, d = m(ids([train_q(k) for k in i])), m(ids([docs[k] for k in i] + [docs[k] for k in neg])); loss = sum(loss_of(q[:, :n], d[:, :n]) for n in ((4, 8, 16, 32, 64) if nested else (64,))); o.zero_grad(); loss.backward(); o.step()
    return m
@torch.no_grad()
def hit(m, n=64): D = F.normalize(m(ids(docs))[:, :n], dim=-1); Q = F.normalize(m(ids([q for q, _ in test_q]))[:, :n], dim=-1); return (Q @ D.T).argmax(1).eq(torch.tensor([i for _, i in test_q])).float().mean().item()
words = sum(max(range(len(P)), key=lambda j: len(set(q.split()) & set(docs[j].split()) - set(FILL))) == i for q, i in test_q) / len(test_q); print(f"right passage first: common words {words:.0%} | untrained network {hit(Encoder()):.0%}")
print("right after … rounds:  ", "  ".join(f"{n:4}" for n in (60, 100, 150, 250)))
for name, hard in (("random other passages ", 0), ("also hard ones        ", 1)): print(name, "  ".join(f"{hit(train(hard, 0, n)):4.0%}" for n in (60, 100, 150, 250)))
normal, nested = train(1, 0, 500), train(1, 1, 500); print("numbers kept:          ", "  ".join(f"{n:4}" for n in (64, 32, 16, 8, 4)))
for name, m in (("cut off, normal       ", normal), ("cut off, Matryoshka   ", nested)): print(name, "  ".join(f"{hit(m, n):4.0%}" for n in (64, 32, 16, 8, 4)))
