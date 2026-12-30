# Purpose: solution to the exercise: show it or keep quiet? From how likely the suggestion is accepted, how long it is and how long he needs to read it. Then set the limit from old data, per language.
def worth(p, chars, keep=.8, typing=.22, repair=.30, read=.45): return p * chars * (keep * typing - (1 - keep) * repair) - read          # seconds gained by showing it
def show(p, chars, **k): return worth(p, chars, **k) > 0
def limit(past, chars):          # past: (likely, accepted?); is the forecast honest, and from where on is it worth showing?
    best = max({p for p, _ in past} | {1.01}, key=lambda c: sum(worth(1. if ok else 0., chars) for p, ok in past if p >= c)); return best
if __name__ == "__main__":
    for p, c in ((.1, 12), (.1, 60), (.5, 5), (.5, 30), (.9, 4)): print(f"{p:.0%} likely, {c:2} characters: {worth(p, c):+.2f} s → {'show' if show(p, c) else 'keep quiet'}")
    past = [(i / 100, (i * 37) % 100 < i) for i in range(1, 100)]; print("limit for 20 characters:", limit(past, 20), "| for 8:", limit(past, 8)); assert show(.5, 30) and not show(.1, 12) and limit(past, 8) > limit(past, 20)
