# Purpose: solution to the exercise: advice from the facts of a case, and the turning point in tickets a month.
def advise(gap, changes_weekly=False, must_cite=False, examples=0, prompt_tries=0, volume=0):          # gap: “knowledge”, “behaviour” (form, tone, judgement) or “cost”
    if prompt_tries < 5: return "prompt: try it properly first, with examples and an eval"
    if gap == "knowledge" or changes_weekly or must_cite: return "RAG: put the facts into the prompt"
    if examples < 200: return "collect data: fewer than 200 checked examples"
    if gap == "cost" and volume < 500_000: return "stay: the volume doesn't pay for the upkeep"
    return "fine-tune: small model, LoRA, exam beforehand"
def turning_point(once, per_year, prompt_price, tuned_price, years=2): return (once + years * per_year) / (12 * years * (prompt_price - tuned_price))
if __name__ == "__main__":
    C = {"prices that change every week": dict(gap="knowledge", changes_weekly=True, examples=5000, prompt_tries=9), "reports in the house style": dict(gap="behaviour", examples=900, prompt_tries=12), "tickets, 30,000 a month": dict(gap="cost", examples=2000, prompt_tries=8, volume=30_000), "tickets, 5 million a month": dict(gap="cost", examples=2000, prompt_tries=8, volume=5_000_000), "“the prompt doesn't work”": dict(gap="behaviour", examples=900, prompt_tries=1), "diagnoses with 60 examples": dict(gap="behaviour", examples=60, prompt_tries=10)}
    for n, c in C.items(): print(f"{n:31} → {advise(**c)}")
    assert advise(**C["prices that change every week"]).startswith("RAG") and advise(**C["“the prompt doesn't work”"]).startswith("prompt") and advise(**C["tickets, 5 million a month"]).startswith("fine-tune")
    t = turning_point(218_000, 246_000, .0448, .00324); assert 711_000 < t < 712_000; print(f"\nturning point: {t:,.0f} tickets a month")
