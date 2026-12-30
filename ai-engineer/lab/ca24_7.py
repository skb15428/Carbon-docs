# Purpose: solution to the exercise: the service as a machine with states. An order goes from station to station; every station may fall over at any moment and is simply tried again; nothing's switched on without an exam; and there's always a way back to the version before.
import random
NEXT = {"uploaded": "checked", "checked": "training", "training": "exam", "exam": "ready", "ready": "live"}
class Crash(Exception): pass
class Service:
    def __init__(s, check, train, exam, quota=2): s.f, s.jobs, s.live, s.old, s.quota, s.log = dict(check=check, train=train, exam=exam), {}, {}, {}, quota, []
    def upload(s, who, key, file):          # the same key twice: the same job
        if key in s.jobs: return s.jobs[key]
        if sum(j["who"] == who and j["state"] not in ("live", "refused", "failed") for j in s.jobs.values()) >= s.quota: raise PermissionError("two jobs at a time")
        s.jobs[key] = dict(key=key, who=who, file=file, state="uploaded", tries=0, why=None, steps=0); return s.jobs[key]
    def step(s, key):          # one station further; True: there's still something to do
        j = s.jobs[key]
        if j["state"] not in NEXT or j["state"] == "ready": return False
        try:
            if j["state"] == "uploaded": bad = s.f["check"](j["file"]); j.update(state="refused", why=bad) if bad else j.update(state="checked")
            elif j["state"] == "checked": j.update(state="training")
            elif j["state"] == "training": j["model"] = s.f["train"](j); j.update(state="exam")
            else: new, before = s.f["exam"](j["model"]), s.f["exam"](s.live[j["who"]]["model"]) if j["who"] in s.live else 0.; j.update(state="ready", mark=new) if new >= max(.6, before - .01) else j.update(state="failed", why=f"exam {new:.0%}, the old one {before:.0%}", mark=new)
            j["tries"] = 0
        except Crash:
            j["tries"] += 1
            if j["tries"] > 5: j.update(state="failed", why="falls over every time")
        return j["state"] in NEXT and j["state"] != "ready"
    def switch(s, key):
        j = s.jobs[key]
        if j["state"] != "ready": raise PermissionError(f"not without an exam ({j['state']})")
        s.old[j["who"]] = s.live.get(j["who"]); s.live[j["who"]] = j; j["state"] = "live"
    def back(s, who): s.live[who], s.old[who] = s.old[who], s.live[who]
if __name__ == "__main__":
    r = random.Random(0)
    def train(j):          # saves its state every 100 steps; now and then the machine falls over
        while j["steps"] < 400:
            if r.random() < .15: raise Crash
            j["steps"] += 100; s.log.append(1)
        return j["file"]["good"]
    s = Service(lambda f: None if f["n"] >= 50 else f"only {f['n']} examples", train, lambda m: m); go = lambda k: [None for _ in iter(lambda: s.step(k), False)] and s.jobs[k]["state"] or s.jobs[k]["state"]
    s.upload("asha", "a1", dict(n=500, good=.84)); s.upload("asha", "a1", dict(n=500, good=.84)); print("first version:", go("a1"), f"{s.jobs['a1']['mark']:.0%}, steps calculated: {len(s.log) * 100}"); assert len(s.jobs) == 1 and len(s.log) == 4, "falls over, but nothing's calculated twice"; s.switch("a1")
    s.upload("asha", "a2", dict(n=20, good=.9)); print("too few:", go("a2"), "→", s.jobs["a2"]["why"]); s.upload("asha", "a3", dict(n=500, good=.71)); print("worse:", go("a3"), "→", s.jobs["a3"]["why"]); s.upload("asha", "a4", dict(n=900, good=.91)); go("a4")
    try: s.switch("a3"); assert False
    except PermissionError as e: print("switch on all the same?", e)
    s.switch("a4"); s.back("asha"); assert s.live["asha"]["key"] == "a1"; s.back("asha"); assert s.live["asha"]["key"] == "a4"; s.upload("ravi", "r1", dict(n=99, good=.8)); s.upload("ravi", "r2", dict(n=99, good=.8))
    try: s.upload("ravi", "r3", dict(n=99, good=.8)); assert False
    except PermissionError: print("everything right")
