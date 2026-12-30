# Purpose: solution to the exercise: a small home for agents. Everything that happens is a line in a book; after a crash it goes on where it was, without doing anything twice. It asks a person before dangerous things, can wait for days, and stops at three limits.
import json, os, tempfile
class Home:
    def __init__(s, file, tools, ask=(), steps=20, money=50.): s.file, s.tools, s.ask, s.steps, s.money = file, tools, set(ask), steps, money
    def book(s): return [json.loads(l) for l in open(s.file)] if os.path.exists(s.file) else []
    def note(s, **e):
        with open(s.file, "a") as f: f.write(json.dumps(e) + "\n"); f.flush(); os.fsync(f.fileno())
    def answer(s, step, yes, who): s.note(kind="answer", step=step, yes=yes, who=who)          # a person has decided, perhaps days later, on another machine
    def go(s, agent, now=0):          # → ("done", result), ("waiting", question) or ("stopped", reason)
        B = s.book(); did = {e["step"]: e["result"] for e in B if e["kind"] == "did"}; said = {e["step"]: e for e in B if e["kind"] == "answer"}; asked = {e["step"] for e in B if e["kind"] == "ask"}; plan = {e["step"]: e["act"] for e in B if e["kind"] == "plan"}; spent = sum(e.get("cost", 0) for e in B); seen = []
        for k in range(s.steps + 1):
            if k not in plan:
                if spent >= s.money: return "stopped", f"money: ₹{spent:.0f}"
                if k == s.steps: return "stopped", f"{k} steps"
                act, cost = agent(seen); s.note(kind="plan", step=k, act=act, cost=cost); plan[k] = act; spent += cost
            tool, x = plan[k]
            if tool == "done": return "done", x
            if k not in did:
                if tool in s.ask:
                    if k not in said:
                        if k not in asked: s.note(kind="ask", step=k)
                        return "waiting", (k, tool, x)          # nothing's running any more; the book's enough
                    if not said[k]["yes"]: did[k] = "refused"; s.note(kind="did", step=k, result="refused"); seen.append("refused"); continue
                did[k] = s.tools[tool](x, key=f"{os.path.basename(s.file)}-{k}"); s.note(kind="did", step=k, result=did[k])          # the key: if it falls over right here the receiver recognises the repetition
            seen.append(did[k])
if __name__ == "__main__":
    sent, crash = {}, [True]
    def look(x, key): return f"{x} is in stock"
    def mail(x, key):
        sent.setdefault(key, x)
        if crash and crash.pop(): raise SystemError("machine gone")          # sent, but not noted any more
        return "sent"
    def agent(seen): return ([["look", "MX-410"], ["mail", "It's in stock."], ["done", f"{seen[-1:]}"]][min(len(seen), 2)], 1.5)
    f = tempfile.mktemp(); H = lambda: Home(f, dict(look=look, mail=mail), ask=["mail"]); print(H().go(agent)); print(H().go(agent), "← asked again, still only waiting"); H().answer(1, True, "Meera")
    try: H().go(agent)
    except SystemError as e: print("crash:", e)
    print(H().go(agent), "| mails:", list(sent.values()), "| plans paid for:", sum(e["kind"] == "plan" for e in H().book())); assert len(sent) == 1 and sum(e["kind"] == "ask" for e in H().book()) == 1
    g = tempfile.mktemp(); r = Home(g, dict(look=look), steps=20, money=10).go(lambda seen: (["look", "x"], 1.5)); print("a loop:", r); assert r[0] == "stopped" and "money" in r[1]
    f = tempfile.mktemp(); h = Home(f, dict(look=look, mail=mail), ask=["mail"]); h.go(agent); h.answer(1, False, "Meera"); assert h.go(agent) == ("done", "['refused']") and len(sent) == 1; print("everything right")
