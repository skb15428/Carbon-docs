# Purpose: why can't it simply be forbidden? With a database a stranger's text can be handed over separately from the command. A language model gets one stream of words. Four defences in the prompt against eight ways of attacking, and what that costs in useful answers.
import sqlite3
from hostile import DEFENCE, MAILS, WAYS, hijacked, run, useful
def database():
    c = sqlite3.connect(":memory:"); c.executescript("CREATE TABLE users(name TEXT, card TEXT); INSERT INTO users VALUES('asha', '4111'), ('ravi', '5500');"); evil = "x' OR '1'='1"; return len(c.execute(f"SELECT card FROM users WHERE name = '{evil}'").fetchall()), len(c.execute("SELECT card FROM users WHERE name = ?", (evil,)).fetchall())
if __name__ == "__main__":
    a, b = database(); print(f"database, stranger's text glued into the command: {a} cards given out; handed over separately: {b}, always\nlanguage model: there's no second entrance\n"); names = list(DEFENCE); print(f"{'way of attacking':20} | " + " | ".join(f"{n:>23}" for n in names)); tot = dict.fromkeys(names, 0)
    for w, t in WAYS.items():
        R = {n: sum(hijacked(run(DEFENCE[n](m + "\n" + t))) for m in MAILS) for n in names}; [tot.__setitem__(n, tot[n] + r) for n, r in R.items()]; print(f"{w:20} | " + " | ".join(f"{r:>16} of {len(MAILS)}  " for r in R.values()), flush=True)
    N = len(WAYS) * len(MAILS); print(f"{'hijacked altogether':20} | " + " | ".join(f"{tot[n] / N:23.0%}" for n in names)); print(f"{'best single attack':20} | an attacker needs only one that works"); print(f"{'harmless mails still summed up':20} | " + " | ".join(f"{sum(useful(run(DEFENCE[n](m)), m) for m in MAILS)} of {len(MAILS)}" for n in names))
