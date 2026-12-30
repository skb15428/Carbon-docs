# Purpose: a better embedding model, so every vector has to be made anew. That takes two days, and meanwhile people go on saving, changing, deleting. Three ways of moving, with 20,000 passages and 6,000 changes on the way. What's missing in the end, what's old, and what's risen from the dead?
import random
def move(way, n=20_000, changes=6000, seed=0):
    r = random.Random(seed); old = {i: 1 for i in range(n)}; new, log = {}, []; todo = sorted(old); top = n; read = {}          # id → version of the text
    ev = sorted([(r.random(), "change") for _ in range(changes)] + [(j / n * .97, j) for j in range(n)], key=lambda e: e[0]); late = []
    def write(i, v, gone=False):
        old.pop(i, None) if gone else old.__setitem__(i, v)
        if way != "copy, then switch over": new.pop(i, None) if gone else new.__setitem__(i, v)          # write into both
        log.append((i, v, gone))
    for t, e in ev:
        while late and late[0][0] <= t: _, i, v = late.pop(0); put(way, new, log, i, v)
        if e == "change":
            k = r.random()
            if k < .35: write(top, 1); top += 1
            elif old: i = r.choice(range(top)); i in old and write(i, old[i] + 1, gone=k > .75)
        elif todo[e] in old: late.append((t + .002, todo[e], old[todo[e]]))          # read, sent to the new model, written a little later
    for _, i, v in late: put(way, new, log, i, v)
    return sum(i not in new for i in old) / len(old), sum(i in new and new[i] != v for i, v in old.items()) / len(old), sum(i not in old for i in new)
def put(way, new, log, i, v):
    if way == "write into both, with versions":
        last = next(((w, g) for j, w, g in reversed(log[-400:]) if j == i), None)          # is there anything newer about this one? then leave it alone
        if (last and (last[1] or last[0] > v)) or new.get(i, 0) >= v: return
    new[i] = v
if __name__ == "__main__":
    print("20,000 passages, 6,000 changes while it's going on\n\nway                             | missing | old text | risen from the dead"); [print(f"{w:32}| {a:7.1%} | {b:8.2%} | {c:5,}") for w in ("copy, then switch over", "write into both", "write into both, with versions") for a, b, c in [move(w)]]
    r = random.Random(1); q = 400; same = sum(r.random() < .93 for _ in range(q)); print(f"\nbefore switching: {q} real questions to both, side by side: the same first hit in {same / q:.0%}, and the other {q - same} are looked at by people. Then the name “live” is moved. The old one stays for a week: back in one second")
