# Purpose: step 1: text → batches. Random windows, the answer is the same window one word further on, and a part at the END is set aside. Without files on the disk being read into memory completely.
import ast, glob, os, random, warnings, numpy as np, torch
from b3_4 import train_fast
from b3_5 import Tokenizer
DIR = "/tmp/gpt"
def text():          # plain English that everyone has at home: the descriptions (docstrings) inside Python's own program files and all the packages installed on my machine
    out = []; warnings.simplefilter("ignore")
    for f in sorted(glob.glob(os.path.dirname(os.__file__) + "/**/*.py", recursive=True)):
        if "/test" in f: continue
        try: T = ast.parse(open(f, encoding="utf8").read())
        except Exception: continue
        for n in ast.walk(T):
            if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Module)) and (d := ast.get_docstring(n)) and len(d) > 60: out.append(d)
    out = list(dict.fromkeys(out)); random.Random(0).shuffle(out); return "<|end|>".join(out)          # the same description only once; mixed, so that the exam part isn't only about the packages from S to Z
def prepare(size=2048):
    os.makedirs(DIR, exist_ok=True); t = text(); tok = Tokenizer.learn(t[:20_000_000], size, ["<|end|>"]); tok.save(DIR + "/tok.json"); ids = np.array(tok.encode(t, True), np.uint16); n = int(len(ids) * .9); ids[:n].tofile(DIR + "/train.bin"); ids[n:].tofile(DIR + "/val.bin"); return t, tok, ids
class Batches:
    def __init__(s, name, T, B, seed=0): s.d, s.T, s.B, s.g = np.memmap(f"{DIR}/{name}.bin", np.uint16, "r"), T, B, torch.Generator().manual_seed(seed)
    def __call__(s): i = torch.randint(len(s.d) - s.T - 1, (s.B,), generator=s.g).tolist(); w = torch.from_numpy(np.stack([s.d[a:a + s.T + 1] for a in i]).astype(np.int64)); return w[:, :-1], w[:, 1:]          # the question, and the answer one word further
if __name__ == "__main__":
    t, tok, ids = prepare(); print(f"{len(t) / 1e6:.2f} million letters → {len(ids):,} pieces ({len(t) / len(ids):.2f} letters each), {os.path.getsize(DIR + '/train.bin') / 1e6:.1f} MB on the disk"); b = Batches("train", 8, 2); x, y = b(); f = lambda r: " | ".join(tok.decode([i]) for i in r.tolist()); print("\nquestion:", f(x[0]), "\nanswer:  ", f(y[0])); print(f"\n8 words = 8 exercises at once: after {f(x[0, :3])!r} comes {tok.decode([y[0, 2].item()])!r}")
    c = np.bincount(ids, minlength=len(tok)); p = c / c.sum(); q = p[p > 0]; print(f"\nyardsticks: knowing nothing {np.log(len(tok)):.2f}, only knowing how frequent each piece is {-(q * np.log(q)).sum():.2f}"); pairs = np.unique(ids[:-1].astype(int) * 5000 + ids[1:], return_counts=True); h = pairs[1] / pairs[1].sum(); print(f"only knowing the piece before it {-(h * np.log(h)).sum() + (q * np.log(q)).sum():.2f} (counted on the same text, so too good)")
