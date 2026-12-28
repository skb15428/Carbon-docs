# Purpose: several people read the same pages. One question, four answers: the pages of the question are stored once and counted. Only whoever writes something of their own into a shared page gets a copy (copy on write). How many pages does that save, with four answers and with a common system prompt?
PAGE = 16
class Shared:
    def __init__(s): s.count, s.new, s.copies, s.table, s.n = {}, 0, 0, {}, {}
    def page(s): s.new += 1; s.count[s.new] = 1; return s.new
    def start(s, who, tokens): s.table[who] = [s.page() for _ in range(-(-tokens // PAGE))]; s.n[who] = tokens
    def fork(s, a, b): s.table[b] = list(s.table[a]); s.n[b] = s.n[a]; [s.count.__setitem__(p, s.count[p] + 1) for p in s.table[a]]          # only the table is copied, not the notes
    def write(s, who):
        t = s.table[who]
        if s.n[who] % PAGE == 0: t.append(s.page())
        elif s.count[t[-1]] > 1: s.count[t[-1]] -= 1; t[-1] = s.page(); s.copies += 1          # others still read this page: copy it first
        s.n[who] += 1
    def used(s): return sum(c > 0 for c in s.count.values())
if __name__ == "__main__":
    S = Shared(); S.start("a", 1000); [S.fork("a", x) for x in "bcd"]; print(f"question of 1,000 tokens: {S.used()} pages, four answers begin: still {S.used()}"); [S.write(w) for w in "abcd"]; print(f"each writes 1 token: {S.used()} pages, {S.copies} copied (the last one, half full); the page is now {S.table['a'][-1]}, {S.table['b'][-1]}, {S.table['c'][-1]}, {S.table['d'][-1]}")
    [S.write(w) for _ in range(199) for w in "abcd"]; alone = 4 * -(-1200 // PAGE); print(f"after 200 tokens each: {S.used()} pages instead of {alone}: {1 - S.used() / alone:.0%} saved\n\n60 people, the same system prompt of 1,500 tokens, 1,000 tokens of their own")
    a, b = 60 * -(-2500 // PAGE), -(-1500 // PAGE) + 60 * -(-1000 // PAGE); print(f"  everybody by themselves {a:,} pages, start stored once {b:,}: {1 - b / a:.0%} saved = {a / b:.1f} times as many people")
