# finder.py: the search model (bge-small, 33 million weights) and the reranker (MiniLM, 23 million) opened up in PyTorch so that they can go on learning; plus the shop's search with questions full of in-house words. Used by page 133.
import json, os, re, time, numpy as np, onnx, torch, torch.nn as nn, torch.nn.functional as F
from onnx import numpy_helper
from tokenizers import Tokenizer
from lab import DIR
from rag_first import P as PASS; from shop import DOCS, Q
torch.set_grad_enabled(True); torch.set_num_threads(2); IDS = [p[0] for p in PASS]; TEXT = [f"{DOCS[d][0]}: {h}\n{t}" for _, d, h, t in PASS]; ASK = "Represent this sentence for searching relevant passages: "
class Enc(nn.Module):
    def __init__(s, name="bge"):
        super().__init__(); s.rank = name == "reranker"; g = onnx.load(f"{DIR}/{name}/model.onnx").graph; I = {i.name: torch.tensor(numpy_helper.to_array(i).copy()) for i in g.initializer}; pre = "bert." if s.rank else ""; M = [n.input[1] for n in g.node if n.op_type == "MatMul" and n.input[1] in I]; e = pre + "embeddings."; s.L = 6 if s.rank else 12; q = lambda t: nn.Parameter(t.contiguous())
        s.words, s.places, s.types = q(I[e + "word_embeddings.weight"]), q(I[e + "position_embeddings.weight"]), q(I[e + "token_type_embeddings.weight"]); s.n0 = nn.ParameterList([q(I[e + "LayerNorm.weight"]), q(I[e + "LayerNorm.bias"])]); s.W, s.b, s.n = nn.ParameterList(), nn.ParameterList(), nn.ParameterList()
        for l in range(s.L):
            p = f"{pre}encoder.layer.{l}."; s.W += [q(I[M[6 * l + k]].T) for k in range(6)]; s.b += [q(I[p + n + ".bias"]) for n in ("attention.self.query", "attention.self.key", "attention.self.value", "attention.output.dense", "intermediate.dense", "output.dense")]; s.n += [q(I[p + a + "LayerNorm." + b]) for a in ("attention.output.", "output.") for b in ("weight", "bias")]
        if s.rank: s.head = nn.ParameterList([q(I[k]) for k in ("bert.pooler.dense.weight", "bert.pooler.dense.bias", "classifier.weight", "classifier.bias")])
        s.t = Tokenizer.from_file(f"{DIR}/{name}/tokenizer.json"); s.t.enable_truncation(160); s.t.enable_padding()
    def forward(s, texts):          # texts: strings, or pairs (question, passage) for the reranker
        e = s.t.encode_batch(texts); ids, m, ty = (torch.tensor([getattr(x, k) for x in e]) for k in ("ids", "attention_mask", "type_ids")); ln = lambda x, w, b: F.layer_norm(x, (384,), w, b, 1e-12); x = ln(s.words[ids] + s.places[:ids.shape[1]] + s.types[ty], *s.n0)
        for l in range(s.L):
            lin = lambda k, x: F.linear(x, s.W[6 * l + k], s.b[6 * l + k]); q, k, v = (lin(i, x).view(*x.shape[:2], 12, 32).transpose(1, 2) for i in range(3)); a = F.scaled_dot_product_attention(q, k, v, attn_mask=m.bool()[:, None, None]).transpose(1, 2).reshape(x.shape); N = s.n[4 * l:4 * l + 4]; x = ln(x + lin(3, a), N[0], N[1]); x = ln(x + lin(5, F.gelu(lin(4, x))), N[2], N[3])
        return F.linear(torch.tanh(F.linear(x[:, 0], *s.head[:2])), *s.head[2:])[:, 0] if s.rank else F.normalize(x[:, 0], dim=1)
    @torch.no_grad()
    def vec(s, texts, B=32): return torch.cat([s(texts[i:i + B]) for i in range(0, len(texts), B)])
NICK = dict(Falcon="manual-mx-410", Sparrow="manual-mx-210", Pancake="manual-ic-80", Breeze="manual-af-30", Spring="manual-wp-9", Whistle="manual-kt-17", Drum="manual-pc-5", Pearl="manual-rc-18", Stick="manual-hb-6", Domino="manual-ts-2")          # what the service desk calls the appliances
TALK = {"Technical data": (["how many watts does the {} have?", "size and weight of the {}", "{}: capacity?"], ["how heavy is the {}?", "power rating of the {}"]), "Error messages": (["the {} shows a code, what does it mean?", "{} blinks and stops", "fault on the display of the {}"], ["customer reads an error off the {}", "red light on the {}, what now?"]), "Cleaning and care": (["how do I clean the {}?", "{} smells, how to wash it", "care tips for the {}"], ["can parts of the {} go in the dishwasher?", "the {} is dirty inside"]), "Safety": (["what must nobody do with the {}?", "{} and children, warnings", "is the {} dangerous when wet?"], ["safety rules for the {}", "when should the {} not be used?"])}
SLANG = {"returns-2026#How to send something back": (["customer needs a yellow label", "who pays for the yellow label?", "print a yellow label"], ["yellow label not found, what now?"]), "delivery#Failed delivery": (["ghost parcel, what do we do?", "courier reports a ghost parcel", "third ghost parcel this week"], ["what happens after a ghost parcel?"]), "refunds#Cash on delivery": (["door money back, how?", "refund for door money", "customer paid with door money"], ["he wants his door money"]), "account#Two-step login": (["second key lost", "switch on the second key", "customer has no second key"], ["how does the second key work?"]), "damaged#Missing parts": (["Monday box, what do I tell them?", "another Monday box", "customer got a Monday box"], ["Monday box: do we send the rest?"]), "warranty#Making a claim": (["grey slip please", "how do I open a grey slip?", "what goes on the grey slip?"], ["customer asks for a grey slip"])}
HELD = [("Falcon", "Safety"), ("Sparrow", "Cleaning and care"), ("Pancake", "Error messages"), ("Breeze", "Technical data"), ("Whistle", "Safety"), ("Pearl", "Error messages"), ("Stick", "Cleaning and care"), ("Domino", "Technical data")]          # these combinations never occur in training
def desk(part):          # part 0: training, 1: exam, 2: exam with combinations never seen
    out = [(f.format(n), f"{d}#{h}") for n, d in NICK.items() for h, F_ in TALK.items() if f"{d}#{h}" in IDS and ((n, h) in HELD) == (part == 2) for f in F_[min(part, 1)]]; return out + ([(q, p) for p, F_ in SLANG.items() for q in F_[part]] if part < 2 else [])
NORMAL = [(q, set(r)) for q, _, r, _ in Q if r]          # the 55 ordinary questions
def places(m, qs, V=None): V = m.vec(TEXT) if V is None else V; return (m.vec([ASK + q for q in qs]) @ V.T).argsort(1, descending=True)
def recall(m, pairs, k=1, V=None): R = places(m, [q for q, _ in pairs], V); return sum(any(IDS[i] in (p if isinstance(p, set) else {p}) for i in R[j, :k]) for j, (_, p) in enumerate(pairs)) / len(pairs)
def exam(m, V=None): V = m.vec(TEXT) if V is None else V; return {n: (recall(m, T, 1, V), recall(m, T, 4, V)) for n, T in (("in-house words", desk(1)), ("new combinations", desk(2)), ("55 ordinary questions", NORMAL))}
def show(e): return " | ".join(f"{a:4.0%} / {b:4.0%}" for a, b in e.values())
def train(m, D, hard=None, steps=60, lr=3e-5, B=24, loss="group", tau=.05, seed=0):          # D: (question, passage id); hard: question → list of wrong passages that look right
    o = torch.optim.AdamW(m.parameters(), lr, weight_decay=.01); r = np.random.default_rng(seed); at = {i: k for k, i in enumerate(IDS)}
    for s in range(steps):
        b, used = [], set()
        for j in r.permutation(len(D)):          # no passage twice in a group: otherwise a right one would count as wrong
            if D[j][1] not in used: b.append(D[j]); used.add(D[j][1])
            if len(b) == B: break
        T = [at[p] for _, p in b] + ([at[h] for q, _ in b for h in list(hard[q])[:1] if h not in used] if hard else []); T = list(dict.fromkeys(T)); q, v = m([ASK + x for x, _ in b]), m([TEXT[i] for i in T]); z = q @ v.T
        if loss == "group": l = F.cross_entropy(z / tau, torch.arange(len(b)))
        else: pos = z[torch.arange(len(b)), torch.arange(len(b))]; neg = z[torch.arange(len(b)), (torch.arange(len(b)) + 1) % len(b)]; l = F.relu(.2 - pos + neg).mean()          # “triplet”: one right, one wrong, a distance
        l.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); [g.__setitem__("lr", lr * min(1, (s + 1) / 6) * (1 - .9 * s / steps)) for g in o.param_groups]; o.step(); o.zero_grad()
    return m
def keep(name, f=None):
    p = f"{DIR}/cache/find-{name}.pt"; m = Enc("reranker" if name.startswith("rank") else "bge")
    if not os.path.exists(p): torch.save({k: v.half() for k, v in f(m).state_dict().items()}, p)
    m.load_state_dict({k: v.float() for k, v in torch.load(p).items()}); return m
if __name__ == "__main__":
    m = Enc(); from lab import embed; print("the same vectors as before:", float((m.vec(TEXT[:8]) * torch.tensor(np.array(embed(TEXT[:8])))).sum(1).min())); print(len(desk(0)), "training pairs,", len(desk(1)), "+", len(desk(2)), "exam questions"); print("before", show(exam(m))); t = time.time(); train(m, desk(0), steps=30); print("after 30 steps", show(exam(m)), round(time.time() - t), "s")
