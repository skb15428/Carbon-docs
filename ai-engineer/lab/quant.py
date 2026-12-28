# quant.py: a real transformer (bge-small, 33 million parameters, 32 bits) opened up in PyTorch, so that its weights can be rounded in different ways and the damage measured on the shop's search. Used by page 109. pip install onnx
import numpy as np, onnx, torch, torch.nn.functional as F
from onnx import numpy_helper
from tokenizers import Tokenizer
from lab import DIR
torch.set_num_threads(2); torch.set_grad_enabled(False); NAMES = ("query", "key", "value", "out", "up", "down")
class Bert:
    def __init__(s):
        g = onnx.load(f"{DIR}/bge/model.onnx").graph; I = {i.name: torch.tensor(numpy_helper.to_array(i).copy()) for i in g.initializer}; M = [n.input[1] for n in g.node if n.op_type == "MatMul" and n.input[1] in I]; e = "embeddings."
        s.words, s.places, s.types, s.n0 = I[e + "word_embeddings.weight"], I[e + "position_embeddings.weight"], I[e + "token_type_embeddings.weight"], (I[e + "LayerNorm.weight"], I[e + "LayerNorm.bias"]); s.W, s.b, s.n = {}, {}, {}
        for l in range(12):
            p = f"encoder.layer.{l}."; B = [p + "attention.self.query.bias", p + "attention.self.key.bias", p + "attention.self.value.bias", p + "attention.output.dense.bias", p + "intermediate.dense.bias", p + "output.dense.bias"]
            for k, name in enumerate(NAMES): s.W[l, name], s.b[l, name] = I[M[6 * l + k]].T.contiguous(), I[B[k]]          # W: one row per output
            s.n[l] = [(I[p + q + "LayerNorm.weight"], I[p + q + "LayerNorm.bias"]) for q in ("attention.output.", "output.")]
        s.t = Tokenizer.from_file(f"{DIR}/bge/tokenizer.json"); s.t.enable_truncation(256); s.t.enable_padding()
    def __call__(s, texts, W=None, watch=None):          # W: other weights; watch(layer, name, input) sees what flows into each table
        W = W or s.W; e = s.t.encode_batch(texts); ids = torch.tensor([x.ids for x in e]); m = torch.tensor([x.attention_mask for x in e]).bool(); ln = lambda x, n: F.layer_norm(x, (384,), n[0], n[1], 1e-12); x = ln(s.words[ids] + s.places[:ids.shape[1]] + s.types[0], s.n0)
        def lin(l, n, x): watch and watch(l, n, x[m]); return F.linear(x, W[l, n], s.b[l, n])
        for l in range(12):
            q, k, v = (lin(l, n, x).view(*x.shape[:2], 12, 32).transpose(1, 2) for n in NAMES[:3]); a = F.scaled_dot_product_attention(q, k, v, attn_mask=m[:, None, None]).transpose(1, 2).reshape(x.shape); x = ln(x + lin(l, "out", a), s.n[l][0]); x = ln(x + lin(l, "down", F.gelu(lin(l, "up", x))), s.n[l][1])
        return F.normalize(x[:, 0], dim=1)
def round_to(W, bits, group=None):          # to 2^bits steps; one scale for the whole table (group=None), per row (0) or per group of so many numbers
    top = 2 ** (bits - 1) - 1; S = W.reshape(-1)[None] if group is None else W if group == 0 else W.reshape(-1, group); k = S.abs().amax(1, keepdim=True).clamp(min=1e-9) / top; return ((S / k).round().clamp(-top - 1, top) * k).reshape(W.shape)
def all_with(model, f): return {k: f(w) for k, w in model.W.items()}
def shop_test(model, W=None):          # similarity to the original vectors; how many questions find a right passage in first place, among the first 4
    from rag_first import P; from shop import DOCS, Q; known = [x for x in Q if x[2]]; T = [f"{DOCS[d][0]}: {h}\n{t}" for _, d, h, t in P]; q = ["Represent this sentence for searching relevant passages: " + x[0] for x in known]
    if not hasattr(model, "orig"): model.orig = torch.cat([model(T), model(q)])
    a = model.orig if W is None else torch.cat([model(T, W), model(q, W)]); R = (a[len(T):] @ a[:len(T)].T).argsort(1, descending=True); hit = lambda n: sum(any(P[i][0] in x[2] for i in R[j, :n]) for j, x in enumerate(known)); return dict(same=float((a * model.orig).sum(1).mean()), first=hit(1), four=hit(4), of=len(known))
