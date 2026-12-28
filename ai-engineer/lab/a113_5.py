# Purpose: the exercise: a contract test for engines. All of them promise the same interface, and all have little peculiarities. Before each switch or update: are the pieces of the stream together the same as the whole answer, are stop words and limits kept, are the numbers in the bill right, is a place free again when somebody hangs up?
TOK = lambda s: s.split(" ")
class Engine:          # a pretend engine with the usual interface. bugs: peculiarities one meets in real life
    def __init__(s, *bugs): s.bugs, s.busy = set(bugs), 0
    def words(s, prompt, n): return [f"{w}{i}" for i, w in zip(range(n), ["the", "kettle", "is", "back", "STOP", "again", "today"] * 99)]
    def stream(s, prompt, max_tokens=16, stop=None):
        if not prompt: raise ValueError("400: empty prompt") if "no error" not in s.bugs else StopIteration
        s.busy += 1; out = []; end = "length"
        try:
            for w in s.words(prompt, max_tokens + ("one too many" in s.bugs)):
                if stop and w.startswith(stop) and "ignores stop" not in s.bugs: end = "stop"; "stop word stays" in s.bugs and out.append(w) or 0; break
                out.append(w); yield dict(text=(" " if len(out) > 1 and "loses spaces" not in s.bugs else "") + w)
            yield dict(text="", finish=end, usage=dict(prompt=len(TOK(prompt)), completion=len(out) + ("counts wrongly" in s.bugs)))
        finally:
            if "forgets hang-ups" not in s.bugs or len(out) >= max_tokens: s.busy -= 1
    def complete(s, prompt, **k): P = list(s.stream(prompt, **k)); return dict(text=" ".join(p["text"].strip() for p in P if p["text"]), **{k: v for k, v in P[-1].items() if k != "text"})
def contract(e):
    bad = []; check = lambda name, ok: ok or bad.append(name); q = "where is my order"; whole = e.complete(q); P = list(e.stream(q)); text = "".join(p["text"] for p in P); check("stream = whole answer", text == whole["text"]); check("limit kept", len(TOK(whole["text"])) == 16 and whole["finish"] == "length")
    s = e.complete(q, stop="STOP"); check("stop word", "STOP" not in s["text"] and s["finish"] == "stop"); check("bill", whole["usage"] == dict(prompt=4, completion=len(TOK(whole["text"])))); g = e.stream(q); next(g); next(g); g.close(); check("hung up → place free", e.busy == 0); e.busy = 0
    try: list(e.stream("")); check("mistake reported", False)
    except ValueError as x: check("mistake reported", str(x).startswith("400"))
    except Exception: check("mistake reported", False)
    return bad
if __name__ == "__main__":
    assert contract(Engine()) == []; print("a clean engine: contract kept"); BUGS = {"loses spaces": "stream = whole answer", "one too many": "limit kept", "ignores stop": "stop word", "counts wrongly": "bill", "forgets hang-ups": "hung up → place free", "no error": "mistake reported"}
    for b, want in BUGS.items(): r = contract(Engine(b)); assert want in r, (b, r); print(f"engine that “{b}”: noticed by {r}")
