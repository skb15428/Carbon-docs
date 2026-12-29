# Purpose: solution to the exercise: choose cases for people out of everything that's come in: serious ones first, unsure ones, nothing twice, and always a share at random, so that you can still say how good you are.
import random, re
def norm(t): return re.sub(r"\W+|\d+", " ", t.lower()).strip()
def pick(cases, n, chance=.2, seed=0):          # cases: dict(id, text, damage 0..3, sure 0..1)
    r = random.Random(seed); lucky = r.sample(cases, int(n * chance)); seen, out = {norm(c["text"]) for c in lucky}, [dict(c, why="at random") for c in lucky]; ids = {c["id"] for c in lucky}
    for c in sorted(cases, key=lambda c: (-c["damage"], c["sure"])):
        if len(out) == n: break
        if c["id"] in ids or norm(c["text"]) in seen: continue
        seen.add(norm(c["text"])); out.append(dict(c, why="serious" if c["damage"] >= 2 else "unsure"))
    return out
if __name__ == "__main__":
    r = random.Random(3); T = ["Where is order {}?", "Mixer smokes, order {}", "You charged me twice, {}", "Is {} the right number?", "Thanks for {}!", "Can I change {}?", "The lid of {} is missing", "Invoice for {} please", "Kettle leaks, {}", "When does {} arrive?", "Cancel {}", "Wrong colour, {}"]; C = [dict(id=i, text=T[k := r.choices(range(12), [40, 2, 6, 12, 40, 9, 8, 12, 3, 20, 9, 7])[0]].format(r.randint(1000, 9999)), damage=[0, 3, 2, 0, 0, 0, 1, 0, 2, 0, 0, 1][k], sure=round(r.random(), 2)) for i in range(400)]; P = pick(C, 10); [print(f"{p['why']:9} | damage {p['damage']} | sure {p['sure']:.2f} | {p['text']}") for p in P]; assert len(P) == 10 and sum(p["why"] == "at random" for p in P) == 2 and any("smokes" in p["text"] for p in P); print("same sentence with another number: only once")
