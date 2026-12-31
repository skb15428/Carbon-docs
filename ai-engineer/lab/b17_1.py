# Purpose: step 1: the dataset as a file. One line of JSON per case, with an id that never changes, what a right answer must contain, the kind of case, and tags. The loader refuses a file with mistakes in it, and the file has a fingerprint, so results always say which version of the exam they belong to.
import hashlib, json, os
import evalset as E
F = "/tmp/eval/shop-60.jsonl"
def write():
    os.makedirs(os.path.dirname(F), exist_ok=True)
    with open(F, "w") as f:
        for x in E.ITEMS: f.write(json.dumps({"id": f"shop-{x['id']:03}", "question": x["q"], "must_contain": x["want"], "kind": x["kind"], "source": x["where"], "tags": ["must-pass"] if x["kind"] == "should refuse" else []}, ensure_ascii=False) + "\n")
def load(path=F):
    rows, problems, seen = [], [], set()
    for n, line in enumerate(open(path), 1):
        try: r = json.loads(line)
        except ValueError: problems.append(f"line {n}: not JSON"); continue
        for k in ("id", "question", "must_contain", "kind"):
            if k not in r: problems.append(f"line {n}: no {k}")
        if r.get("id") in seen: problems.append(f"line {n}: id {r['id']} twice")
        if r.get("kind") != "should refuse" and not r.get("must_contain"): problems.append(f"line {n}: nothing a right answer must contain")
        seen.add(r.get("id")); rows.append(r)
    if problems: raise ValueError("the exam file has mistakes:\n  " + "\n  ".join(problems))
    return rows, hashlib.sha256(open(path, "rb").read()).hexdigest()[:10]
if __name__ == "__main__":
    write(); rows, fp = load(); print(f"{len(rows)} cases, fingerprint {fp}\nfirst line: {open(F).readline().strip()}")
    print("kinds:", ", ".join(f"{k} {sum(r['kind'] == k for r in rows)}" for k in dict.fromkeys(r["kind"] for r in rows)))
    bad = "/tmp/eval/broken.jsonl"; L = open(F).read().splitlines(); L[3] = L[2]; L[7] = L[7].replace('"must_contain": ["', '"must_contain": [], "x": ["'); L[11] = L[11][:-5]; open(bad, "w").write("\n".join(L) + "\n")
    try: load(bad)
    except ValueError as e: print("\n" + str(e))
