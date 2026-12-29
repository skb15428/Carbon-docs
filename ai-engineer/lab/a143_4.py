# Purpose: three well-known tools for looking at traces count differently: per whole answer, per step, or nothing (you run it yourself). What does the same traffic cost, for a chat with 3 steps and for an agent with 25?
RATE = 90
def per_trace(n, steps, seats): return seats * 39 + max(0, n - 10_000) / 1000 * 2.5          # LangSmith-like: seats, plus so much per 1,000 answers ($; the price per 1,000 is an assumption)
def per_step(n, steps, seats): u = n * (steps + 1); return 29 + max(0, u - 100_000) / 100_000 * 8          # Langfuse-like: units = answers + steps + marks
def own(n, steps, seats): return 180 + n * steps * 2.2e3 / 1e9 * 25 * .3 + 4 * 17          # Phoenix or Langfuse on your own server ($): machine, storage at 2.2 kB per step, 4 hours of care a month
if __name__ == "__main__":
    print("a month, 5 people                     | per answer | per step | run it yourself   (₹)")
    for name, n, s in (("chat, 50,000 answers × 3 steps", 50_000, 3), ("chat, 2 million × 3", 2_000_000, 3), ("agent, 50,000 × 25", 50_000, 25), ("agent, 2 million × 25", 2_000_000, 25)): V = [f(n, s, 5) * RATE for f in (per_trace, per_step, own)]; print(f"{name:37} | " + " | ".join(f"{v:9,.0f}{'*' if v == min(V) else ' '}" for v in V))
    print("\n* cheapest. Look at the unit first, then at the price list. And: seats, how long it's kept, whether your data may leave the house")
