# Purpose: solution to the exercise: the bubble by formula and by timetable, and memory per card for ZeRO.
from a135_4 import plan
def bubble(stations, portions): return (stations - 1) / (portions + stations - 1)
def zero(n, cards, stage, weight=2, grad=2, adam=8): return n * (weight / (cards if stage >= 3 else 1) + grad / (cards if stage >= 2 else 1) + adam / (cards if stage >= 1 else 1)) / 1e9
def portions_for(stations, most): m = 1; [m := m + 1 for _ in range(999) if bubble(stations, m) > most]; return m
if __name__ == "__main__":
    for p, m in ((4, 1), (4, 8), (8, 16)): a, b = bubble(p, m), plan(p, m)[1]; print(f"{p} stations, {m:2} portions: formula {a:.0%}, timetable {b:.0%}"); assert abs(a - b) < .011
    print("portions needed for at most 10% waiting:", {p: portions_for(p, .10) for p in (2, 4, 8, 16)}); print("8B on 8 cards, GB each:", {f"stage {s}": round(zero(8e9, 8, s), 1) for s in range(4)}); assert zero(8e9, 8, 0) == 96 and zero(8e9, 8, 3) == 12 and portions_for(4, .1) == 27
