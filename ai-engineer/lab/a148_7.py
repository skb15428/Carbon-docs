# Purpose: solution to the exercise: an incident as an object: it knows its level, writes the timeline by itself, calculates the times, and can only be closed when a test, a measure and a message to those affected are there.
class Incident:
    def __init__(s, title, level, t): s.title, s.level, s.line, s.done = title, level, [(t, "noticed")], {}
    def note(s, t, what): s.line.append((t, what)); return s
    def add(s, kind, text): s.done.setdefault(kind, []).append(text); return s
    def missing(s): need = ["cause", "test", "measure"] + (["message"] if s.level <= 2 else []); return [k for k in need if k not in s.done] + ([] if any(w == "stopped" for _, w in s.line) else ["stopped"])
    def close(s): m = s.missing(); return "closed" if not m else "still open: " + ", ".join(m)
    def minutes(s, a, b): t = {w: x for x, w in s.line}; return t[b] - t[a]
if __name__ == "__main__":
    I = Incident("60 instead of 45 days", 2, 458).note(-0, "began").note(483, "work begins").note(518, "stopped"); print(I.close()); I.add("cause", "old PDF in the index").add("test", "family of 5"); print(I.close()); I.add("measure", "only approved files, Asha, 9 Jan").add("message", "231 people, 12 Dec"); print(I.close()); print("until noticed", I.minutes("began", "noticed"), "| until stopped", I.minutes("noticed", "stopped"), "minutes"); assert I.close() == "closed" and I.minutes("began", "noticed") == 458
