# Purpose: keep ten versions of a data set without storing it ten times. Cut it into pieces, name each piece by its contents, and a version is only a list of names. That's how DVC, lakeFS and the snapshots of Iceberg work.
import hashlib, numpy as np
class Store:
    def __init__(s): s.pieces, s.versions = {}, {}
    def save(s, name, rows, size=10_000):
        L = []
        for i in range(0, len(rows), size): b = rows[i:i + size].tobytes(); h = hashlib.sha256(b).hexdigest()[:10]; s.pieces.setdefault(h, b); L.append(h)
        s.versions[name] = L; return hashlib.sha256("".join(L).encode()).hexdigest()[:8]
    def load(s, name, dtype=np.int64, cols=8): return np.frombuffer(b"".join(s.pieces[h] for h in s.versions[name]), dtype).reshape(-1, cols)
    def mb(s): return sum(map(len, s.pieces.values())) / 1e6
    def differ(s, a, b): A, B = s.versions[a], s.versions[b]; return sum(x != y for x, y in zip(A, B)) + abs(len(A) - len(B)), max(len(A), len(B))
if __name__ == "__main__":
    r = np.random.default_rng(0); X = r.integers(0, 10**6, (1_000_000, 8)); S, copies = Store(), 0; ids = {}
    for v in range(1, 11): X = np.concatenate([X, r.integers(0, 10**6, (20_000, 8))]) if v > 1 else X; X = X.copy(); X[r.integers(0, len(X)), 3] += 1 if v == 5 else 0; ids[v] = S.save(f"v{v}", X); copies += X.nbytes / 1e6
    print(f"ten versions, each 2% longer, in v5 one single number corrected\n   ten copies: {copies:,.0f} MB   |   by pieces: {S.mb():,.0f} MB\n"); [print(f"v{a} → v{a + 1}: {S.differ(f'v{a}', f'v{a + 1}')[0]} of {S.differ(f'v{a}', f'v{a + 1}')[1]} pieces new") for a in (3, 4, 5)]
    print(f"\nname of the version from its contents: v4 = {ids[4]}, v5 = {ids[5]}. The run notes “{ids[4]}”, and in a year load('v4') gives exactly these {len(S.load('v4')):,} rows")
