# Purpose: three small mistakes with the format that ruin a fine-tune. The model was trained with “# message ⏎ ticket = ”. What happens if the server puts the message in differently, if the end sign is missing in training, or if the question is learnt as well as the answer?
import tune, torch
from tune import CTX, END, TEST, enc, keep, score, tuned
WRAP = {"exactly as in training": lambda m: f"# {m}\nticket = ", "a space missing at the end": lambda m: f"# {m}\nticket =", "two lines instead of one": lambda m: f"# {m}\n\nticket = ", "no # at the front": lambda m: f"{m}\nticket = ", "“ticket: ” instead of “ticket = ”": lambda m: f"# {m}\nticket: ", "with a greeting in front": lambda m: f"# You are a helpful assistant.\n# {m}\nticket = "}
def with_wrap(f, m, T, n=76): old = tune.ASK; tune.ASK = f; s = score(m, T, n); tune.ASK = old; return s
def batch2(pairs, end=True, all_=False):          # like tune.batch, but without the end sign or with the question learnt too
    R = [(enc(tune.ASK(m)), enc(a) + ([END] if end else [])) for m, a in pairs]; n = min(CTX, max(len(p) + len(a) for p, a in R)); x, y = torch.full((len(R), n), END), torch.full((len(R), n), -100)
    for i, (p, a) in enumerate(R): t = (p + a)[:n]; x[i, :len(t)] = torch.tensor(t); k = 1 if all_ else len(p); y[i, k - 1:len(t) - 1] = torch.tensor(t[k:])
    return x, y
def other(name, **kw):
    def f(): old = tune.batch; tune.batch = lambda p: batch2(p, **kw); m = tuned(); tune.batch = old; return m
    return keep(name, f)
if __name__ == "__main__":
    m = keep("full-800st", lambda: tuned(steps=800)); print(f"{'how the server writes the question':36}| valid JSON | tickets right")
    for n, f in WRAP.items(): s = with_wrap(f, m, TEST); print(f"{n:36}| {s['json']:10.0%} | {s['all']:.0%}")
    print("\ntrained with 1,600 examples, 400 steps  | valid JSON | tickets right | tokens written"); L = lambda s: sum(len(enc(w)) for w in s["out"]) / len(s["out"])
    for n, k in (("only the answer is learnt", keep("full-1600", tuned)), ("end sign forgotten", other("full-noend", end=False)), ("question learnt too", other("full-all", all_=True))): s = score(k, TEST); print(f"{n:40}| {s['json']:10.0%} | {s['all']:13.0%} | {L(s):.0f}", flush=True)
    w = score(other("full-noend", end=False), TEST[:1])["out"][0]; print("\nwithout an end sign it goes on writing:", w[:130].replace("\n", "⏎"))
