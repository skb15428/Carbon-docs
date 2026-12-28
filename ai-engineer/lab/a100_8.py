# Purpose: the exercise: the traffic light for a conversation. A small state machine decides who's speaking: wait, answer, interrupt, fill silence, hang up. It only gets events with times, so that every situation can be tested in milliseconds.
class Turn:
    def __init__(s, pause=300, long=1500, interrupt=600, filler=700, silence=8000): s.p, s.long, s.i, s.f, s.quiet = pause, long, interrupt, filler, silence; s.state, s.t0, s.done, s.out, s.spoken, s.asked = "listening", 0, False, [], "", 0
    def say(s, t, what): s.out.append((t, what))
    def event(s, t, kind, **k):
        """kinds: speech (customer starts), pause (customer stops; finished=True if the text sounds complete), tick, ready (answer there: text), played (agent has finished)"""
        if s.state == "over": return s.out
        if kind == "speech":
            if s.state == "speaking": s.state, s.t0 = "maybe interrupted", t          # a “hm” or a real interruption? wait and see
            elif s.state in ("listening", "ending", "thinking"): s.say(t, "throw the answer away") if s.state == "thinking" else None; s.state, s.t0, s.asked = "customer", t, 0
        elif kind == "pause":
            if s.state == "maybe interrupted": s.state = "speaking"          # too short: go on speaking
            elif s.state == "customer": s.state, s.t0, s.wait = "ending", t, s.p if k.get("finished") else s.long
        elif kind == "ready" and s.state in ("thinking", "filling"): s.state, s.t0, s.spoken = "speaking", t, k["text"]; s.say(t, "speak: " + k["text"])
        elif kind == "played" and s.state == "speaking": s.state, s.t0 = "listening", t
        elif kind == "tick":
            d = t - s.t0
            if s.state == "ending" and d >= s.wait: s.state, s.t0 = "thinking", t; s.say(t, "think")
            elif s.state == "thinking" and d >= s.f: s.state = "filling"; s.say(t, "speak: One moment, please.")
            elif s.state == "maybe interrupted" and d >= s.i: s.state, s.t0 = "customer", t; s.say(t, f"stop; heard so far: “{s.spoken[:int(len(s.spoken) * k.get('share', .5))]}”")
            elif s.state == "listening" and d >= s.quiet: s.asked += 1; s.t0 = t; s.say(t, "speak: Are you still there?" if s.asked < 3 else "hang up"); s.state = "over" if s.asked >= 3 else s.state
        return s.out
def play(name, events, **k):
    m = Turn(**k); t = 0; E = sorted(events, key=lambda e: e[0]); end = E[-1][0] + 1
    for t in range(0, end, 50): [m.event(a, b, **c) for a, b, *r in E if a == t for c in [r[0] if r else {}]]; m.event(t, "tick")
    print(f"{name}\n   " + " | ".join(f"{a} ms {b}" for a, b in m.out)); return [b for _, b in m.out], [a for a, _ in m.out]
if __name__ == "__main__":
    o, t = play("normal", [(0, "speech"), (2000, "pause", dict(finished=True)), (2700, "ready", dict(text="Yes, 45 days.")), (3600, "played")]); assert o[0] == "think" and t[0] == 2300
    o, t = play("thinks in the middle of the number", [(0, "speech"), (1500, "pause", dict(finished=False)), (2500, "speech"), (3500, "pause", dict(finished=True)), (4000, "tick")]); assert t[0] == 3800 and len(o) == 1
    o, t = play("goes on speaking while the agent is already thinking", [(0, "speech"), (1000, "pause", dict(finished=True)), (1500, "speech"), (2500, "pause", dict(finished=True)), (3000, "tick")]); assert o == ["think", "throw the answer away", "think"]
    o, _ = play("“hm-hm” while listening", [(0, "speech"), (1000, "pause", dict(finished=True)), (1500, "ready", dict(text="You can send it back.")), (2000, "speech"), (2300, "pause"), (4000, "played")]); assert not any("stop" in x for x in o)
    o, _ = play("interrupts", [(0, "speech"), (1000, "pause", dict(finished=True)), (1500, "ready", dict(text="You can send it back.")), (2000, "speech"), (3500, "pause", dict(finished=True)), (4000, "tick")]); assert any("stop" in x for x in o)
    o, _ = play("slow tool", [(0, "speech"), (1000, "pause", dict(finished=True)), (4000, "ready", dict(text="It arrives today.")), (5000, "played")]); assert "speak: One moment, please." in o
    o, _ = play("nobody there any more", [(30000, "tick")]); assert o[-1] == "hang up"
