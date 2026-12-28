# Purpose: the exercise. An approval desk that survives a restart: rules decide between run, ask, two people and never; a request shows its content, expires, is bound to its exact content, is carried out once, can't be approved by whoever started it; and everything is in a record.
import hashlib, json, sqlite3, time
class ApprovalDesk:
    def __init__(self, path=":memory:", now=time.time): self.db = sqlite3.connect(path); self.now = now; self.db.executescript("create table if not exists req(id integer primary key, tool text, args text, by text, need int, yes text default '[]', state text default 'waiting', until real, why text); create table if not exists log(t real, id int, who text, what text)")
    def rule(self, tool, a):                                                  # how many yeses? 0 = run at once, None = never
        if tool in ("read", "draft"): return 0
        if tool == "refund": return 0 if a["amount"] <= 500 else 1 if a["amount"] <= 20000 else 2
        return None if tool in ("delete_backup", "change_rights") else 1      # unknown = ask
    def write(self, id, who, what): self.db.execute("insert into log values(?,?,?,?)", (self.now(), id, who, what)); self.db.commit()
    def request(self, tool, a, by, hours=24):
        n = self.rule(tool, a); state = "never" if n is None else "approved" if n == 0 else "waiting"
        id = self.db.execute("insert into req(tool,args,by,need,state,until) values(?,?,?,?,?,?)", (tool, json.dumps(a, sort_keys=True), by, n or 0, state, self.now() + 3600 * hours)).lastrowid; self.write(id, by, f"asks for {tool} {a}: {state}"); return id
    def decide(self, id, who, yes, why=""):
        tool, by, need, got, state, until = self.db.execute("select tool, by, need, yes, state, until from req where id=?", (id,)).fetchone(); got = json.loads(got)
        if state != "waiting": return state
        if self.now() > until: state = "expired"
        elif who == by: return "your own request: someone else has to decide"
        elif not yes: state = "refused"
        else: got = sorted({*got, who}); state = "approved" if len(got) >= need else "waiting"
        self.db.execute("update req set yes=?, state=?, why=? where id=?", (json.dumps(got), state, why, id)); self.write(id, who, f"{'yes' if yes else 'no'} {why} → {state}"); return state
    def carry_out(self, id, tool, a, do):
        ok = self.db.execute("update req set state='done' where id=? and state='approved' and tool=? and args=? and until>?", (id, tool, json.dumps(a, sort_keys=True), self.now())).rowcount      # one single step: check and mark as done, so that two at once can't both get through
        self.write(id, "program", "carried out" if ok else "not carried out"); return do(a) if ok else "not carried out"
if __name__ == "__main__":
    clock = [0.]; d = ApprovalDesk(now=lambda: clock[0]); pay = lambda a: f"₹{a['amount']:,} paid"; R = lambda n: {"order": 1042, "amount": n}
    i = d.request("refund", R(300), "agent"); print("₹300:   ", d.carry_out(i, "refund", R(300), pay)); i = d.request("refund", R(3499), "agent"); print("₹3,499: ", d.carry_out(i, "refund", R(3499), pay), "| Meena yes:", d.decide(i, "Meena", True), "| with another amount:", d.carry_out(i, "refund", R(34990), pay), "| as shown:", d.carry_out(i, "refund", R(3499), pay), "| again:", d.carry_out(i, "refund", R(3499), pay))
    i = d.request("refund", R(48000), "Ravi"); print("₹48,000:", "Ravi:", d.decide(i, "Ravi", True), "| Meena:", d.decide(i, "Meena", True), "| Meena again:", d.decide(i, "Meena", True), "| Kabir:", d.decide(i, "Kabir", True)); i = d.request("mail", {"to": "all"}, "agent"); clock[0] += 90000; print("mail, answered after 25 hours:", d.decide(i, "Meena", True)); i = d.request("delete_backup", {}, "agent"); print("delete_backup:", d.decide(i, "Meena", True)); print("record:", d.db.execute("select count(*) from log").fetchone()[0], "entries, the last:", d.db.execute("select who, what from log order by rowid desc").fetchone())
