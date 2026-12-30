# Purpose: which model, and how much architecture? First strike out what breaks a hard limit, then take the cheapest that clears the bar. And climb only as many steps as the numbers ask for.
MODELS = [("small, provider", .955, .7, .05, True), ("medium, provider", .980, 1.8, .21, True), ("large, provider", .987, 6.5, 1.10, True), ("large, abroad only", .990, 5.0, .80, False), ("own on 2 GPUs", .972, 1.5, .87, True)]          # right (of what it answers itself), p95, ₹ per question at 20,000 a day, data stay in the country
STEPS = [("only the prompt", .61, 1), ("+ search in the handbook", .84, 6), ("+ order looked up by a tool", .93, 5), ("+ passes on when unsure (20%)", .98, 3), ("+ agent that plans freely", .97, 20), ("+ fine-tuning", .983, 15)]          # right; days of work
if __name__ == "__main__":
    print("model                right   p95   ₹/question"); left = []
    for n, r, p, c, d in MODELS: why = "data leave the country" if not d else "too slow" if p > 3 else "below 97%" if r < .97 else ""; left += [] if why else [(c, n)]; print(f"{n:20} {r:.1%}  {p} s  {c:.2f}   {'✗ ' + why if why else '✓'}")
    print("→", min(left)[1]); print("\nstep                               right   gain per day of work"); last = 0
    for n, r, d in STEPS: print(f"{n:34} {r:.1%}   {(r - last) * 100 / d:+.1f} points{'   ← the bar of 97% is reached: stop here' if last < .97 <= r else ''}"); last = max(last, r)
