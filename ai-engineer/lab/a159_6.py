# Purpose: customer 1 wants an extra. Copy the code, a switch, or build it into the product? Cheap today isn't cheap with eight customers. We count the days over two years.
def fork(n): return 3 * n + n * 2.5 * 8          # copy per customer: 3 days; every improvement has to be put into every copy: 2.5 days per quarter
def switch(n): return 5 + 1.0 * n + (1.0 + .15 * n) * 8          # one code, settings per customer; tests for the combinations
def product(n): return 22 + .3 * n + 1.2 * 8          # thought through once, for all
if __name__ == "__main__":
    print("customers | a copy each | a switch | in the product   (days in 2 years)"); [print(f"{n:9} | {fork(n):11.0f} | {switch(n):8.0f} | {product(n):.0f}") for n in (1, 2, 3, 5, 8, 12)]
    print("\ncheapest:", ", ".join(f"{n}: {min((fork, switch, product), key=lambda f: f(n)).__name__}" for n in range(1, 13))); WISH = {"dates in Hindi": 7, "export for old printer": 1, "ask before a refund": 6, "own logo": 9, "import from TallyPrime": 4}
    print("\n12 customers asked: does anybody else want it?"); [print(f"   {w:24} {k:2} of 12 → " + ("into the product" if k >= 5 else "a switch" if k >= 2 else "no, or paid separately and outside the code")) for w, k in sorted(WISH.items(), key=lambda t: -t[1])]
