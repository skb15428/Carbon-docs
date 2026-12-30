# Purpose: “I had such a good one last month, with something about turmeric …” 200,000 runs are in the history. Find them by looking through all of them, or with an index of words? Really measured. And: is it enough to keep the prompt and run it again when you want to see the answer?
import random, sqlite3, time
def build(n=200_000, seed=0):
    r = random.Random(seed); W = [a + b for a in "ka ri mo ta ve lu sha no pi de go ra".split() for b in "lam nit dor vek sul mar pon tis rag bel hum fen".split()]; d = sqlite3.connect(":memory:"); d.executescript("create table run(id integer primary key, who int, day int, model text, prompt text, answer text, star int); create virtual table find using fts5(prompt, answer, content='run', content_rowid='id')")
    def rows():
        for i in range(n): yield i, r.randrange(2000), r.randrange(180), r.choice(["fast", "clever", "open"]), " ".join(r.choices(W, k=40)) + (" turmeric" if r.random() < .0004 else ""), " ".join(r.choices(W, k=60)), r.random() < .02
    d.executemany("insert into run values(?,?,?,?,?,?,?)", rows()); d.execute("insert into find(find) values('rebuild')"); d.execute("create index i on run(who, day)"); d.commit(); return d
def clock(d, q, *a): T = []; [(t := time.perf_counter(), x := d.execute(q, a).fetchall(), T.append(time.perf_counter() - t)) for _ in range(5)]; return sorted(T)[2] * 1000, len(d.execute(q, a).fetchall())
if __name__ == "__main__":
    d = build(); w = d.execute("select who from run where prompt like '%turmeric%' limit 1").fetchone()[0]; print("200,000 runs of 2,000 people\n\nsearch for “turmeric”                      | time      | found")
    for n, q, a in (("look through everything", "select id from run where prompt like '%turmeric%' or answer like '%turmeric%'", ()), ("index of words", "select rowid from find where find match 'turmeric'", ()), ("index of words, only my own", "select r.id from find f join run r on r.id = f.rowid where find match 'turmeric' and r.who = ?", (w,)), ("my last 50, without a word", "select id from run where who = ? order by day desc limit 50", (w,))): t, k = clock(d, q, *a); print(f"{n:43}| {t:6.2f} ms | {k}")
    from lab import chat
    p = [{"role": "user", "content": "Name a dish with turmeric. Answer in five words at most."}]; print("\nthe same prompt, run six times (small model, temperature 1):"); [print("  ", chat(p, 20, temperature=1., seed=s).strip().replace("\n", " ")) for s in range(6)]
