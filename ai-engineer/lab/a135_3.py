# Purpose: one layer too large for one card: cut the tables themselves (tensor parallelism, as in Megatron). We split the attention heads and the middle part of our real model between 2 and 4 “cards”, check that exactly the same comes out, and count how often they have to talk.
import torch, torch.nn.functional as F
from tune import Net, batch, make
def split(m, N):          # what each card holds: a slice of the columns for q, k, v, up; a slice of the rows for o, down
    c = lambda w, d: w.chunk(N, d); return [[{n: (c(L[n].w, 0)[k], c(L[n].b, 0)[k]) for n in ("q", "k", "v", "up")} | {n: (c(L[n].w, 1)[k], L[n].b) for n in ("o", "down")} for L in m.L] for k in range(N)]
def forward(m, S, x):
    N, talk = len(S), 0; n = x.shape[1]; mask = torch.ones(n, n, dtype=torch.bool).tril()[None, None]; ln = lambda h, i: F.layer_norm(h, h.shape[-1:], m.N[i], m.N[i + 1]); h = m.e[x] + m.p[:n]
    for l in range(4):
        z, part = ln(h, 4 * l), []
        for k in range(N):          # each card: its own heads only
            q, a, v = (F.linear(z, *S[k][l][t]).unflatten(-1, (4 // N, -1)).transpose(1, 2) for t in "qkv"); part.append(F.linear(F.scaled_dot_product_attention(q, a, v, attn_mask=mask).transpose(1, 2).flatten(-2), S[k][l]["o"][0]))
        h = h + sum(part) + S[0][l]["o"][1]; talk += h.numel()          # one adding-up over the line
        z = ln(h, 4 * l + 2); part = [F.linear(F.gelu(F.linear(z, *S[k][l]["up"])), S[k][l]["down"][0]) for k in range(N)]; h = h + sum(part) + S[0][l]["down"][1]; talk += h.numel()
    return ln(h, 16) @ m.e.T, talk
if __name__ == "__main__":
    m = Net(); x, _ = batch(make(8, 1))
    with torch.no_grad():
        ref = m(x); print("cards | weights of the layers per card | largest difference | adding up over the line per step")
        for N in (1, 2, 4): S = split(m, N); y, t = forward(m, S, x); print(f"{N:5} | {sum(v[0].numel() for L in S[0] for v in L.values()):30,} | {float((y - ref).abs().max()):18.1e} | {'none' if N == 1 else f'{2 * len(m.L)} times, {t * 4 / 1e6:.1f} MB'}")
    d, L, tok = 16384, 126, 8192; b = 2 * L * tok * d * 2; print(f"\nfor a 400-billion model (126 layers, width 16,384), 8,192 tokens: {2 * L} times on the way there, {b / 1e9:.0f} GB; and as much again on the way back\nwithin one server (900 GB/s): {2 * b / 900e9:.2f} s; over the network (50 GB/s): {2 * b / 50e9:.1f} s → only within one server")
