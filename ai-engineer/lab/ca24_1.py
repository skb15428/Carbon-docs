# Purpose: customers upload files, and most training runs fail because of the file, not the training. Eight uploads as they really come. A doctor looks at them before a single card is started, and says what's wrong, in which line, and what to do about it.
import json, random, re
from collections import Counter
from tune import ASK, CTX, enc, make
def uploads():
    r = random.Random(0); L = lambda P: [json.dumps({"question": a, "answer": b}) for a, b in P]; ok = make(400, 1); U = {"1 fine": L(ok)}
    U["2 broken lines"] = [x if i % 40 else x[:-9] for i, x in enumerate(L(ok))]; U["3 exam in the practice set"] = L(ok); U["4 far too long"] = L([(a + " Also: " + "please hurry up " * 90, b) if i % 3 == 0 else (a, b) for i, (a, b) in enumerate(ok)])
    U["5 the same question, two answers"] = L([(a, b) if i % 4 else (ok[0][0], json.dumps({**json.loads(b)})) for i, (a, b) in enumerate(ok)]); U["6 card numbers in it"] = L([(a + f" My card: 4111 1111 1111 {r.randrange(1000, 9999)}", b) if i % 25 == 0 else (a, b) for i, (a, b) in enumerate(ok)])
    U["7 one kind is nearly everything"] = L([p for p in make(4000, 2) if json.loads(p[1])["kind"] == "late"][:380] + ok[:20]); U["8 only twelve examples"] = L(ok[:12]); return U
def doctor(lines, exam):          # → [(how bad, what, where)]
    out, P = [], []
    for i, l in enumerate(lines):
        try: d = json.loads(l); P.append((d["question"], d["answer"]))
        except (ValueError, KeyError): out.append(("stop", "not readable", i + 1))
    if len(out) > 1: out = [("stop", f"{len(out)} lines not readable", out[0][2])]
    norm = lambda t: re.sub(r"\W+", " ", t.lower()).strip(); E = {norm(q) for q, _ in exam}; leak = [i for i, (q, _) in enumerate(P) if norm(q) in E]; leak and out.append(("stop", f"{len(leak)} exam questions are in the practice set", leak[0] + 1))
    long = [i for i, (q, a) in enumerate(P) if len(enc(ASK(q))) + len(enc(a)) + 1 > CTX]; long and out.append(("stop" if len(long) > len(P) * .05 else "note", f"{len(long)} examples too long, the answer would be cut off", long[0] + 1))
    by = {}; [by.setdefault(norm(q), set()).add(a) for q, a in P]; two = [q for q, a in by.items() if len(a) > 1]; two and out.append(("stop", f"{sum(len(by[q]) for q in two)} different answers to the same question", 1 + next(i for i, (q, _) in enumerate(P) if norm(q) == two[0])))
    card = [i for i, (q, a) in enumerate(P) if re.search(r"\b(?:\d[ -]?){15}\d\b", q + a)]; card and out.append(("stop", f"card numbers in {len(card)} examples", card[0] + 1))
    kinds = Counter(json.loads(a).get("kind") for _, a in P if a.startswith("{")); top = kinds.most_common(1)[0] if kinds else ("", 0); top[1] > .8 * len(P) and out.append(("ask", f"{top[1] / len(P):.0%} are of the kind “{top[0]}”", None)); len(P) < 50 and out.append(("ask", f"only {len(P)} examples, from 200 on it gets useful", None)); return out
if __name__ == "__main__":
    U, exam, own = uploads(), make(60, 77), make(400, 1)[:60]          # number 3 has cut its exam out of its own practice file
    for n, L in U.items(): D = doctor(L, own if n[0] == "3" else exam); print(f"{n:33}", "→ goes to the card" if not D else "; ".join(f"{a.upper()}: {t}" + (f" (line {i})" if i else "") for a, t, i in D))
    print("\nwithout a doctor: 7 of 8 would have been trained; 6 of them for nothing or, worse, with a splendid exam result")
