# Purpose: two very different questions to the same numbers. Training: “all customers, three columns, a year”. The app: “this one customer, everything, now”. The same table once by columns (Parquet) and once by customer (key → row). Measured.
import os, sqlite3, tempfile, time, numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
def best(f, n=7): return min((lambda t: (f(), time.perf_counter() - t)[1])(time.perf_counter()) for _ in range(n)) * 1000
if __name__ == "__main__":
    n, k = 1_000_000, 20; r = np.random.default_rng(0); T = pa.table({"customer": np.arange(n), **{f"f{i}": r.normal(size=n).round(3) for i in range(k)}})
    with tempfile.TemporaryDirectory() as d:
        pq.write_table(T, f"{d}/offline.parquet", row_group_size=100_000); db = sqlite3.connect(f"{d}/online.db"); cols = ", ".join(f"f{i} REAL" for i in range(k)); db.execute(f"CREATE TABLE f (customer INTEGER PRIMARY KEY, {cols})")
        M = [T[f"f{i}"].to_numpy() for i in range(k)]; db.executemany(f"INSERT INTO f VALUES ({','.join('?' * (k + 1))})", zip(range(n), *[c.tolist() for c in M])); db.commit(); who = 777_123
        one = lambda: pq.read_table(f"{d}/offline.parquet", filters=[("customer", "=", who)]).to_pylist(); two = lambda: db.execute("SELECT * FROM f WHERE customer = ?", (who,)).fetchone()
        three = lambda: [pc.mean(c).as_py() for c in pq.read_table(f"{d}/offline.parquet", columns=["f1", "f7", "f12"]).columns]; four = lambda: db.execute("SELECT avg(f1), avg(f7), avg(f12) FROM f").fetchone()
        print("1 million customers, 20 features              | columns (offline) | by customer (online)"); print(f"the app: one customer, all 20 features        | {best(one):14.1f} ms | {best(two):.3f} ms"); print(f"training: three columns of everybody          | {best(three):14.1f} ms | {best(four, 3):.0f} ms")
        print(f"on the disk                                   | {os.path.getsize(f'{d}/offline.parquet') / 1e6:14.0f} MB | {os.path.getsize(f'{d}/online.db') / 1e6:.0f} MB\n\nso both, filled from the same definition: one with the whole history, one with only the latest value")
