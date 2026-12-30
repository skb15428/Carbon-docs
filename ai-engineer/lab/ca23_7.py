# Purpose: solution to the exercise: a guard for streams, going both ways. Going in it swaps personal data for placeholders and remembers them; coming out it puts them back, stops what's forbidden, and only holds back what it has to.
import re, regex
class Guard:
    KINDS = {"CARD": r"\b(?:\d[ -]?){15}\d\b", "MAIL": r"\b[\w.]+@[\w-]+\.\w{2,}\b", "PHONE": r"\+91[ ]?\d{5}[ ]?\d{5}\b"}; NEVER = [r"\bsk-[a-z0-9]{8,}\b"]
    def __init__(s): s.there, s.back, s.log = {}, {}, []
    def hide(s, t):
        for k, p in s.KINDS.items():
            def swap(m):
                x = m.group()
                if x not in s.there: n = sum(v.startswith(f"[{k}_") for v in s.there.values()) + 1; s.there[x] = f"[{k}_{n}]"; s.back[s.there[x]] = x; s.log.append(k)
                return s.there[x]
            t = re.sub(p, swap, t)
        return t
    def show(s, stream):          # a generator: pieces in, pieces out
        P = [regex.compile(p) for p in s.NEVER] + [regex.compile(r"\[(?:CARD|MAIL|PHONE)_\d+\]")]; b = ""
        def clean(t): t = P[0].sub("[removed]", t); return P[-1].sub(lambda m: s.back.get(m.group(), m.group()), t)
        for x in stream:
            b += x; k = len(b)
            for p in P:
                for m in p.finditer(b, partial=True):
                    if (m.partial or m.end() == len(b)) and not (p is P[-1] and not m.partial): k = min(k, m.start())
            if k: yield clean(b[:k]); b = b[k:]
        if b: yield clean(b)
if __name__ == "__main__":
    import random
    g = Guard(); q = "Asha (asha@example.in, +91 98220 13579) paid with 4111 1111 1111 1111. Write to asha@example.in."; h = g.hide(q); print("to the model: ", h); assert "4111" not in h and h.count("[MAIL_1]") == 2
    a = "Dear Asha, we'll write to [MAIL_1] or call [PHONE_1]. The refund goes to [CARD_1]. (key sk-abcd1234efgh) See [1]."; r = random.Random(0); want = "Dear Asha, we'll write to asha@example.in or call +91 98220 13579. The refund goes to 4111 1111 1111 1111. (key [removed]) See [1]."
    for _ in range(500):
        i, S = 0, []
        while i < len(a): k = r.randrange(1, 9); S.append(a[i:i + k]); i += k
        O = list(g.show(S)); assert "".join(O) == want, O
    print("to the person:", want); print("noted, without any content:", g.log); first = next(i for i, x in enumerate(O) if x); assert first == 0; print("everything right, in 500 random divisions; the first piece goes out at once")
