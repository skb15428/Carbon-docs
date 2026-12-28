# Purpose: how does a change get into the file? 40 real places in Python's library, each with a small change, written down in four formats, with the little inaccuracies models make (a wrong line number, a tab instead of blanks, a line quoted from memory). Really applied with "patch" and with search/replace: does it fit, and does it hit the right place?
import difflib, os, random, re, subprocess, tempfile, tiktoken
from a87_1 import SRC
enc = tiktoken.get_encoding("o200k_base"); n = lambda t: len(enc.encode(t, disallowed_special=())); R = random.Random(5); CASES = []
while len(CASES) < 40:                                                        # a line with "return", in the middle of a file, gets a different content
    f = R.choice([f for f in SRC if SRC[f].count("\n") > 200]); L = SRC[f].splitlines(keepends=True); i = R.randrange(20, len(L) - 20)
    if re.match(r"\s+return \w", L[i]) and len(L[i]) < 80: CASES.append((f, i))
def slip(lines, kind):                                                        # what models get wrong when they quote
    if kind == "blanks": return [re.sub(r"^ {8}", "\t", l) if k == 1 else l for k, l in enumerate(lines)]
    if kind == "memory": return [l.replace("self.", "this.") if "self." in l and k == 0 else l.rstrip("\n") + "  # …\n" if k == 0 else l for k, l in enumerate(lines)]
    return lines
def patch(old, hunk, off):                                                    # unified diff with a line number that's a little wrong
    with tempfile.TemporaryDirectory() as d: open(d + "/f", "w").write(old); open(d + "/p", "w").write(hunk); r = subprocess.run(["patch", "-s", "--no-backup-if-mismatch", d + "/f", d + "/p"], capture_output=True, text=True); return open(d + "/f").read() if r.returncode == 0 else None
def replace(old, a, b): return old.replace(a, b, 1) if old.count(a) == 1 else None                # must occur exactly once, otherwise an error
def tolerant(old, a, b):                                                      # like that, but blanks at the beginning don't count, and one line of the surroundings may be wrong
    if old.count(a) == 1: return old.replace(a, b, 1)
    O, A = old.splitlines(keepends=True), a.splitlines(keepends=True); hits = [(sum(x.split() == y.split() for x, y in zip(O[i:i + len(A)], A)), i) for i in range(len(O) - len(A) + 1)]; best = max(hits)[0]; at = [i for s, i in hits if s == best]
    if best < len(A) - 1 or len(at) != 1: return None
    i = at[0]; B = b.splitlines(keepends=True); k = next(j for j, (x, y) in enumerate(zip(A, B)) if x != y); lead = re.match(r"\s*", O[i + k])[0]; return "".join(O[:i + k] + [lead + B[k].lstrip()] + O[i + k + 1:])
res = {k: [0, 0, 0, 0] for k in ("whole file anew", "unified diff", "search/replace, exact", "search/replace, tolerant")}      # right, error, wrong place, tokens
for j, (f, i) in enumerate(CASES):
    old = SRC[f]; L = old.splitlines(keepends=True); new = re.sub(r"return (.*)", r"return check(\1)", L[i]); want = "".join(L[:i] + [new] + L[i + 1:]); kind = ["exact", "blanks", "memory", "exact"][j % 4]; off = R.choice([-3, 0, 2, 7]); ctx = slip(L[i - 2:i], kind); after = L[i + 1:i + 3]
    hunk = f"--- a/f\n+++ b/f\n@@ -{i - 1 + off},5 +{i - 1 + off},5 @@\n" + "".join(" " + l for l in ctx) + "-" + L[i] + "+" + new + "".join(" " + l for l in after); a, b = "".join(ctx) + L[i], "".join(ctx) + new
    for k, got, t in (("whole file anew", want, n(old)), ("unified diff", patch(old, hunk, off), n(hunk)), ("search/replace, exact", replace(old, a, b), n(a) + n(b)), ("search/replace, tolerant", tolerant(old, a, b), n(a) + n(b))): r = res[k]; r[0] += got == want; r[1] += got is None; r[2] += got is not None and got != want; r[3] += t
print(f"{'40 changes, half quoted a little wrong':40} right | error message | wrong place | tokens written | ₹ per change"); [print(f"{k:40} {a:5} | {e:13} | {w:11} | {t / 40:14,.0f} | {t / 40 * 400e-6:6.2f}") for k, (a, e, w, t) in res.items()]
