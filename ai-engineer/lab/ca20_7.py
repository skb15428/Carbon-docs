# Purpose: two prompts side by side, one example, the right-hand answer looks nicer. So you take that one. How often is it really the better one? A is right in 82 of 100 cases, B in 72. Chosen by one look, by five, by thirty.
import random
def choose(n, a=.82, b=.72, rounds=20_000, seed=0):
    r = random.Random(seed); right = draw = 0
    for _ in range(rounds): x, y = sum(r.random() < a for _ in range(n)), sum(r.random() < b for _ in range(n)); draw += x == y; right += x > y
    return right / rounds, draw / rounds
def first_side(rounds=20_000, seed=1): r = random.Random(seed); return sum(r.random() < .5 + .08 for _ in range(rounds)) / rounds          # two equally good answers; people take the left one a little more often (assumption: 58%)
if __name__ == "__main__":
    print("A is really better (82 against 72 of 100)\n\nexamples | A chosen | a draw | B chosen, the worse one"); [print(f"{n:8} | {w:8.0%} | {d:6.0%} | {1 - w - d:.0%}") for n in (1, 3, 5, 10, 30, 100) for w, d in [choose(n)]]
    print(f"\ntwo equally good answers, names visible, always the same side: the left one “wins” in {first_side():.0%} → mix the sides, cover the names")
