# Purpose: the examples all sound the same, and new customers write differently. A larger model writes 240 messages from ready-made tickets, a check throws out the ones in which something is missing, and then we see whether training with them helps with messages from new people.
import json, re
from lab import ask
from tune import NEW, TEST, keep, make, score, tuned
STYLE = ["short and annoyed", "polite and a bit long", "as a question", "without a greeting", "starting with the problem", "starting with the order number"]
SAY = dict(broken="it is broken", late="it has not arrived", wrong="it is the wrong one", missing="a part is missing", refund="wants the money back", replace="wants a new one", call="wants a phone call")
def write(d, style): return ask(f"Write one message from a customer to a shop, at most 30 words, {style}. It must contain: name {d['name']}, city {d['city']}, item {d['item']}, order number {d['order']}. Problem: {SAY[d['kind']]}. The customer {SAY[d['wish']]}. Answer only with the message.", max_tokens=70, temperature=.8, seed=d["order"])
def fits(m, d): low = m.lower(); return [k for k in ("name", "city", "item", "order") if str(d[k]).lower() not in low] + (["too long"] if len(m.split()) > 40 else []) + (["speaks as the shop"] if re.search(r"we (are|will|apolog)|dear customer|thank you for (your|contact)", low) else [])
def synth(n=240): return [(re.sub(r"\s+", " ", write(json.loads(a), STYLE[i % 6])).strip('" '), a) for i, (_, a) in enumerate(make(n, 21))]
def good(): return [(m, a) for m, a in synth() if not fits(m, json.loads(a))]
if __name__ == "__main__":
    S = synth(); W = {}; [W.__setitem__(w, W.get(w, 0) + 1) for m, a in S for w in fits(m, json.loads(a))[:1]]; G = good(); print(f"written: {len(S)}, kept: {len(G)} ({len(G) / len(S):.0%}); thrown out because of: {W}"); [print("  +", m) for m, _ in G[:3]]; [print("  ✗", m, "→", fits(m, json.loads(a))) for m, a in [x for x in S if fits(x[0], json.loads(x[1]))][:2]]
    first = lambda P: len({" ".join(m.split()[:2]) for m, _ in P}); T = make(1600, 1); print(f"\ndifferent beginnings among 200 messages: templates {first(T[:200])}, written by the model {first(G[:200])}\n\ntrained with                            | known: fields | new ways of writing: fields")
    for n, name, D in (("1,600 from templates", "full-1600", T), (f"{1600 - 2 * len(G):,} + {len(G)} written ones, twice", "mix", T[:1600 - 2 * len(G)] + G * 2), (f"only the {len(G)} written ones", "only-synth", G)): m = keep(name, lambda: tuned(data=D)); print(f"{n:39} | {score(m, TEST)['field']:13.0%} | {score(m, NEW)['field']:.0%}", flush=True)
