# Purpose: where do the conversations live? A table with a double key, a number from the app against sending twice, and a memory for long chats. Plus the size: how much is that per day, and how much of it is ever read again?
import sqlite3
db = sqlite3.connect(":memory:"); db.executescript("create table msg(chat text, seq int, app_id text, who text, text text, primary key(chat, seq)) without rowid; create unique index once on msg(chat, app_id);")
def add(chat, app_id, who, text):          # the same message sent twice (bad line, impatient finger) is stored once
    db.execute("insert or ignore into msg select ?, coalesce(max(seq), 0) + 1, ?, ?, ? from msg where chat = ?", (chat, app_id, who, text, chat)); return db.execute("select seq from msg where chat = ? and app_id = ?", (chat, app_id)).fetchone()[0]
def context(n, each=250, last=10, summary=300):          # tokens read for the n-th question of a chat: everything, or a summary + the last ten
    return n * 2 * each, min(n * 2, last) * each + (summary if n * 2 > last else 0)
if __name__ == "__main__":
    print("sent, sent again, next one → numbers", add("c1", "a-77", "user", "Hi"), add("c1", "a-77", "user", "Hi"), add("c1", "a-78", "user", "And now?")); print("plan:", db.execute("explain query plan select * from msg where chat = 'c1' order by seq desc limit 20").fetchone()[3])
    rows, kb = 400e6 * 2, 1.1; print(f"\n{rows / 1e6:,.0f} million rows a day × {kb} KB = {rows * kb / 1e9:.1f} TB a day, {rows * kb * 365 / 1e12:.2f} PB a year. Writes: {rows / 86400 * 2:,.0f} a second at the peak → 32 shards by chat, {rows / 86400 * 2 / 32:,.0f} each")
    age = [(1, .74), (7, .17), (30, .06), (9999, .03)]; print("opened again: " + ", ".join(f"{s:.0%} ≤ {d} days" if d < 9999 else f"{s:.0%} later" for d, s in age), "→ 30 days on fast disks, the rest in cheap object storage\n\nquestion no. | tokens, everything | summary + last 10")
    for n in (1, 5, 20, 60, 200): a, b = context(n); print(f"{n:12} | {a:18,} | {b:,}")
    s = [sum(context(n)[k] for n in range(1, 61)) for k in (0, 1)]; print(f"a chat with 60 questions: {s[0]:,} against {s[1]:,} tokens read, {s[0] / s[1]:.0f} × as many")
