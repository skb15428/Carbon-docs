# Purpose: solution to the exercise: the board between the helpers. Every find goes into a cell, with value, page and origin. The board says what's open, what's confirmed, what's disputed, and which task is the most important next.
from collections import defaultdict
class Board:
    def __init__(s, cells): s.F = {c: [] for c in cells}
    def add(s, cell, value, page, origin): s.F[cell].append((value, page, origin))
    def state(s, c):
        by = defaultdict(set); [by[v].add(o) for v, _, o in s.F[c]]; n = sorted((len(o) for o in by.values()), reverse=True)          # voices = different origins
        return "open" if not n else "disputed" if len(n) > 1 and n[0] < 2 * n[1] + 1 else "confirmed" if n[0] >= 2 else "one source"
    def value(s, c): by = defaultdict(set); [by[v].add(o) for v, _, o in s.F[c]]; return max(by, key=lambda v: len(by[v])) if by else None
    def next(s, k=3): rank = {"disputed": 0, "open": 1, "one source": 2}; return [c for c in sorted((c for c in s.F if s.state(c) in rank), key=lambda c: rank[s.state(c)])][:k]
    def notes(s, c): v = s.value(c); return [p for x, p, _ in s.F[c] if x == v]          # the footnotes for this cell
if __name__ == "__main__":
    b = Board(["rent Arvapur", "rent Belgao", "people Arvapur", "people Belgao"]); b.add("rent Arvapur", 310, "p1", "a"); b.add("rent Arvapur", 310, "p2", "a"); print("two pages, one origin:       ", b.state("rent Arvapur")); b.add("rent Arvapur", 310, "p3", "b"); print("+ an independent one:        ", b.state("rent Arvapur"), b.value("rent Arvapur"), b.notes("rent Arvapur"))
    b.add("rent Belgao", 90, "p4", "c"); b.add("rent Belgao", 180, "p5", "d"); b.add("people Arvapur", 640, "p6", "e"); print({c: b.state(c) for c in b.F}, "\nnext:", b.next())
    assert b.state("rent Arvapur") == "confirmed" and b.next()[0] == "rent Belgao" and b.next()[1] == "people Belgao" and b.value("people Belgao") is None
