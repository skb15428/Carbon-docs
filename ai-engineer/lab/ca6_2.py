# Purpose: before anything's changed: what depends on it? A map of a real, strange project (the library trl): all functions, who calls whom. How large is all of it, how large is the map, and which files and tests does a change to one function touch?
import ast, glob, os, trl
ROOT = os.path.dirname(trl.__file__); FILES = [f for f in glob.glob(ROOT + "/**/*.py", recursive=True)]; short = lambda f: os.path.relpath(f, ROOT)
def read():
    defs, calls, lines, heads = {}, {}, 0, 0
    for f in FILES:
        t = open(f, encoding="utf8").read(); lines += len(t); tree = ast.parse(t)
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)): defs.setdefault(n.name, []).append((short(f), n.lineno)); heads += len(ast.get_source_segment(t, n).split("\n")[0]) + 1
            if isinstance(n, ast.Call): name = getattr(n.func, "id", getattr(n.func, "attr", None)); name and calls.setdefault(name, set()).add(short(f))
    return defs, calls, lines // 4, heads // 4
def reach(name, defs, calls, deep=2):          # files that use it directly, and those that use what's defined there
    seen, now = set(), {name}
    for _ in range(deep): files = set().union(*(calls.get(n, set()) for n in now)); new = files - seen; seen |= new; now = {n for n, w in defs.items() if any(f in new for f, _ in w) and len(w) == 1}
    return seen
if __name__ == "__main__":
    defs, calls, all_, heads = read(); print(f"{len(FILES)} files, {len(defs):,} names, {all_:,} tokens; the map of all heads: {heads:,} tokens ({heads / all_:.0%})\n")
    for n in ("pad", "selective_log_softmax", "get_kbit_device_map"):
        if n in defs: d = calls.get(n, set()); print(f"{n:24} defined in {defs[n][0][0]}:{defs[n][0][1]}, called in {len(d)} files, over a corner {len(reach(n, defs, calls))}")
    names = sorted((len(calls.get(n, ())), n) for n in defs if len(defs[n]) == 1 and not n.startswith("__")); print("\nchange these with care:", ", ".join(f"{n} ({k} files)" for k, n in names[-4:][::-1])); print("never called inside the project:", sum(k == 0 for k, _ in names), "of", len(names), "(interface for others, or dead)")
