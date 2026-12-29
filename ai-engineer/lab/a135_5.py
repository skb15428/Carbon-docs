# Purpose: all three cuts at once. For a model and a cluster we go through every way of sharing out (copies × tensor × pipeline), throw out what doesn't fit into memory, and calculate the time per step. Which one wins, and why?
from dataclasses import dataclass
@dataclass
class Model: name: str; n: float; layers: int; width: int
SMALL, BIG = Model("7B", 7e9, 32, 4096), Model("400B", 405e9, 126, 16384)
FLOPS, INSIDE, OUTSIDE, MEM = 4e14, 900e9, 50e9, 74e9          # useful calculations per second and card; line within a server of 8 and between servers; usable memory
def step(m, dp, tp, pp, group, portions=8, zero=False):          # dp copies, tp cards share each layer, pp stations; group: tokens of all the copies together per step
    cards, tokens = tp * pp, group / dp
    if tokens < 8192: return None, 0          # a copy can't work on less than one text
    hold = m.n / cards * (2 + 2 + (8 / dp if zero else 8)) + m.layers / pp * (tokens / portions * min(portions, pp)) * m.width * 2 / tp * 2; zero_talk = 0
    if zero: hold = m.n / cards * (12 / dp) + m.n / m.layers / tp * 2 * 2 + m.layers / pp * tokens / portions * m.width * 2 / tp * 2; zero_talk = m.n / cards * 2 * (dp - 1) / dp / (INSIDE if dp * cards <= 8 else OUTSIDE)
    if hold > MEM: return None, hold
    calc = 6 * m.n * tokens / cards / FLOPS; bubble = (pp - 1) / (portions + pp - 1); t = calc / (1 - bubble); t += 4 * m.layers / pp * tokens * m.width * 2 * (tp - 1) / tp / (INSIDE if tp <= 8 else OUTSIDE) if tp > 1 else 0; t += 2 * tokens * m.width * 2 / OUTSIDE if pp > 1 else 0; g = 2 * m.n / cards * 2 * (dp - 1) / dp / (INSIDE if dp * cards <= 8 else OUTSIDE); return t + max(0, g - .7 * calc) + max(0, zero_talk - .5 * calc), hold
def ways(m, cards, group):
    out = []
    for tp in (1, 2, 4, 8, 16):
        for pp in (1, 2, 4, 8, 16, 32):
            if cards % (tp * pp) == 0 and pp <= m.layers:
                for z in (False, True):
                    t, h = step(m, cards // (tp * pp), tp, pp, group, zero=z)
                    if t: out.append((group / t / cards, cards // (tp * pp), tp, pp, z, h / 1e9))
    return sorted(out, reverse=True)
if __name__ == "__main__":
    for m, cards, group in ((SMALL, 8, 2 ** 17), (BIG, 64, 2 ** 20), (BIG, 512, 2 ** 20), (BIG, 8192, 2 ** 21)):
        W = ways(m, cards, group); print(f"\n{m.name} on {cards:,} cards, {group:,} tokens per step: {len(W)} ways fit\n   copies × tensor × stations | ZeRO 3 | GB per card | tokens per second and card"); [print(f"   {d:6} × {t:6} × {p:8} | {'yes' if z else 'no':6} | {h:11.0f} | {s:.0f}") for s, d, t, p, z, h in W[:3]]
