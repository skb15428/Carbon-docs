# Purpose: find and replace personal data before a text goes to the model or into a log: patterns with a check digit, and names from the customer's record. What's found, what's missed, and does the answer still work with placeholders?
import re
from lab import ask
def luhn(t): d = [int(c) for c in t if c.isdigit()][::-1]; return sum(d[::2]) + sum(sum(divmod(2 * x, 10)) for x in d[1::2]) and (sum(d[::2]) + sum(sum(divmod(2 * x, 10)) for x in d[1::2])) % 10 == 0
D = [[(i + j) % 5 if i < 5 and j < 5 else 0 for j in range(10)] for i in range(10)]
def verhoeff(t):          # check digit of the Aadhaar number
    d = [[0,1,2,3,4,5,6,7,8,9],[1,2,3,4,0,6,7,8,9,5],[2,3,4,0,1,7,8,9,5,6],[3,4,0,1,2,8,9,5,6,7],[4,0,1,2,3,9,5,6,7,8],[5,9,8,7,6,0,4,3,2,1],[6,5,9,8,7,1,0,4,3,2],[7,6,5,9,8,2,1,0,4,3],[8,7,6,5,9,3,2,1,0,4],[9,8,7,6,5,4,3,2,1,0]]; p = [[0,1,2,3,4,5,6,7,8,9],[1,5,7,6,2,8,3,0,9,4]]; [p.append([p[i - 1][p[1][j]] for j in range(10)]) for i in range(2, 8)]; c = 0
    for i, x in enumerate([int(c) for c in t if c.isdigit()][::-1]): c = d[c][p[i % 8][x]]
    return c == 0
FIND = [("CARD", r"(?<!\d)(?:\d[ -]?){14,15}\d(?!\d)", luhn), ("AADHAAR", r"(?<!\d)[2-9]\d{3}[ -]?\d{4}[ -]?\d{4}(?!\d)", verhoeff), ("PAN", r"\b[A-Z]{3}[ABCFGHLJPT][A-Z]\d{4}[A-Z]\b", None), ("PHONE", r"(?<!\d)(?:\+91[ -]?|0)?[6-9]\d{4}[ -]?\d{5}(?!\d)", None), ("MAIL", r"[\w.+-]+@[\w-]+\.[\w.]+\w", None)]
class Cloak:
    def __init__(s, names=()): s.back, s.names = {}, names
    def hide(s, t):
        for k, p, ok in FIND + [("NAME", rf"\b{re.escape(n)}\b", None) for n in s.names]: t = re.sub(p, lambda g: s.put(k, g[0]) if not ok or ok(g[0]) else g[0], t)
        return t
    def put(s, k, v): key = next((a for a, b in s.back.items() if b == v), None) or f"[{k}_{sum(a.startswith('[' + k) for a in s.back) + 1}]"; s.back[key] = v; return key
    def show(s, t): [t := t.replace(a, b) for a, b in s.back.items()]; return t
if __name__ == "__main__":
    good = "".join(str(x) for x in (2, 3, 4, 5, 6, 7, 8, 9, 0, 1, 2)); aad = next(good + str(c) for c in range(10) if verhoeff(good + str(c))); T = f"I'm Asha Kulkarni, 98220 13579, asha.k@example.com. My card 4111 1111 1111 1111 was charged twice for order 4471. Aadhaar {aad[:4]} {aad[4:8]} {aad[8:]}. Tracking number 1234 5678 9012 3456."
    c = Cloak(["Asha Kulkarni", "Asha"]); h = c.hide(T); print("before:", T, "\n\nto the model:", h, "\n\n(the tracking number stays: its check digit doesn't fit a card)"); a = ask(f"Customer's message: {h}\nWrite a reply of at most two short sentences: greet the customer by the name placeholder, confirm that the double payment for the order is being checked, and that we will write to the mail placeholder.", max_tokens=70); print("\nanswer of the model:", a, "\nto the customer:    ", c.show(a))
    MISS = ["nine eight two two zero one three five seven nine", "asha dot k at example dot com", "the lady from flat 12, Lake Road 14, Kochi", "my sister Meera"]; print("\nmissed by patterns:", [m for m in MISS if Cloak().hide(m) == m])
