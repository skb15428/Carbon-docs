# Purpose: solution to the exercise: only calculate what's changed. Each step gets a fingerprint from its code and its inputs; if it's known, the stored result is used.
import hashlib, inspect
class Lazy:
    def __init__(s): s.store, s.ran = {}, []
    def step(s, f, *inputs): h = hashlib.sha256((inspect.getsource(f) + repr(inputs)).encode()).hexdigest(); s.ran += [f.__name__] if h not in s.store else []; s.store[h] = s.store[h] if h in s.store else f(*inputs); return s.store[h]
def clean(rows): return tuple(x for x in rows if x > 0)
def feature(rows): return sum(rows) / len(rows)
def report(rows): return f"{len(rows)} orders"
def train(f, depth): return round(f * depth, 1)
def everything(L, rows, depth): L.ran.clear(); c = L.step(clean, rows); return L.step(train, L.step(feature, c), depth), L.step(report, c), list(L.ran)
if __name__ == "__main__":
    L = Lazy(); print("first time:          ", everything(L, (5, -1, 7, 9), 3)); print("same again:          ", everything(L, (5, -1, 7, 9), 3)); print("other setting:       ", everything(L, (5, -1, 7, 9), 4)); print("another bad row only:", r := everything(L, (5, -1, 7, 9, -3), 4)); assert r[2] == ["clean"]          # the cleaned rows are the same, so nothing after it runs
