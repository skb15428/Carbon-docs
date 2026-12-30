# Purpose: “85% accuracy”, which of two systems is better? A answers everything. B says “I'll pass you on” when it isn't sure. One number can't show the difference; four can, and one of them is in ₹.
N = 14_000          # questions a day that may be answered alone: parcels and returns
SYS = {"A: answers everything": (1.00, .93, 1.8, .21), "B: passes on 20%": (.80, .98, 1.8, .21), "C: large model, passes on 12%": (.88, .987, 6.5, 1.10)}          # answers itself; of these right; p95 in seconds; ₹ per question
def day(own, right, p95, price, wrong=132): return dict(own=own, right=right, wrong=N * own * (1 - right), p95=p95, gain=N * own * 30 - N * own * (1 - right) * wrong - N * price)
if __name__ == "__main__":
    print("system                        | answers itself | right of these | wrong a day | p95   | brings ₹ a day"); [print(f"{n:29} | {d['own']:14.0%} | {d['right']:14.1%} | {d['wrong']:11.0f} | {d['p95']} s | {d['gain']:,.0f}") for n, s in SYS.items() for d in [day(*s)]]
    BAR = dict(right=.97, own=.75, p95=3.0); ok = [n for n, s in SYS.items() if s[1] >= BAR["right"] and s[0] >= BAR["own"] and s[2] <= BAR["p95"]]; print(f"\nthe bar, said before the drawing: ≥ 97% right, ≥ 75% itself, p95 ≤ 3 s → passes: {', '.join(ok)}")
    print("C brings", f"₹{day(*SYS['C: large model, passes on 12%'])['gain'] - day(*SYS['B: passes on 20%'])['gain']:,.0f}", "a day against B, but makes people wait 6.5 s: the bar isn't only money")
