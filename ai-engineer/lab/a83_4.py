# Purpose: a workflow engine in 30 lines, to understand Temporal and its relatives: the program looks like ordinary code, every step is written down, and after a crash the code runs again from the top but takes the written results instead of acting again (replay). With sleeping for days and waiting for a signal.
import json, sqlite3
class Crash(Exception): pass
class Wait(Exception): pass
class Engine:
    def __init__(self): self.db = sqlite3.connect(":memory:"); self.db.execute("create table event(run text, n int, kind text, name text, value text, primary key(run, n))"); self.now, self.signals, self.acted = 0, {}, []
    def run(self, name, flow, *args):
        hist = self.db.execute("select kind, name, value from event where run=? order by n", (name,)).fetchall(); ctx = Ctx(self, name, hist)
        try: out = flow(ctx, *args); return f"finished: {out}"
        except Wait as w: return f"waiting: {w}"
        except Crash as c: return f"crash: {c}"
class Ctx:
    def __init__(self, e, run, hist): self.e, self.run, self.hist, self.n = e, run, hist, 0
    def _event(self, kind, name, make):
        i, self.n = self.n, self.n + 1
        if i < len(self.hist):                                                # replay: it has happened before
            k, nm, v = self.hist[i]
            if (k, nm) != (kind, name): raise RuntimeError(f"the code has changed: history says {k} {nm}, the program wants {kind} {name}")
            return json.loads(v)
        v = make(); self.e.db.execute("insert into event values(?,?,?,?,?)", (self.run, i, kind, name, json.dumps(v))); return v
    def step(self, name, f, tries=3):
        def make():
            for k in range(tries):
                try: self.e.acted.append(name); return f()
                except ConnectionError as err: last = err
            raise RuntimeError(f"{name} failed {tries} times: {last}")
        return self._event("step", name, make)
    def sleep(self, days):
        until = self._event("timer", f"{days} days", lambda: self.e.now + days)
        if self.e.now < until: raise Wait(f"until day {until}")
    def signal(self, name):
        def make():
            if name not in self.e.signals: raise Wait(f"for “{name}”")
            return self.e.signals[name]
        return self._event("signal", name, make)
flaky = iter([ConnectionError("503"), None]); crash = iter([True, False])
def read(): x = next(flaky, None); (_ for _ in ()).throw(x) if x else None; return {"claim": 4711, "amount": 60_000}
def refund_flow(ctx, claim):
    c = ctx.step("read claim", read)
    if c["amount"] > 50_000: ok = ctx.signal("approval")
    ctx.step("pay", lambda: f"{c['amount']} paid")
    if next(crash, False): raise Crash("power cut after paying")
    ctx.sleep(14); return ctx.step("ask if all is well", lambda: "mail sent")
e = Engine(); go = lambda: print(f"day {e.now:2}: {e.run('claim-4711', refund_flow, 4711):34} really carried out so far: {e.acted}")
go(); e.now = 2; e.signals["approval"] = "Meena"; go(); go(); e.now = 16; go()
print("\nthe history:", [(k, n) for k, n in e.db.execute("select kind, name from event order by n")])
def changed(ctx, claim): ctx.step("read claim", read); ctx.step("check fraud", lambda: "ok"); return "?"
try: e.run("claim-4711", changed, 4711)
except RuntimeError as x: print("a new version of the code meets an old run:", x)
