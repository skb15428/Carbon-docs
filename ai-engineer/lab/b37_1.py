# Purpose: step 1: what labs, Big Tech and startups ask. The interview loops as publicly reported for 2025–26 (company posts, candidate reports), written down as data, then turned into one table: which kinds of round each kind of company runs, and which parts of this book prepare each kind of round.
from bookdata import load
ROUNDS = ["screen", "coding", "AI-assisted coding", "ML depth", "system design", "project deep dive", "values", "case study"]
LOOPS = {   # as reported publicly; loops differ by team and change often, so check with your recruiter
    "AI lab": {"screen": "recruiter call, sometimes a timed practical problem", "coding": "staged, practical problems (a profiler, a rate limiter, bugs in a codebase), not puzzles; one manager dropped it in Oct 2026",
               "ML depth": "for ML and research-engineer roles", "system design": "LLM serving and infrastructure", "project deep dive": "with the hiring manager", "values": "mission and safety, with reading sent ahead"},
    "Big Tech": {"screen": "online test or a phone screen", "coding": "classic, no AI", "AI-assisted coding": "Meta since Oct 2025 (one of two onsite coding rounds); Google piloting with Gemini", "ML depth": "ML or LLM fundamentals",
                 "system design": "LLM or ML system design", "project deep dive": "often the hiring manager", "values": "behavioural round"},
    "AI startup": {"screen": "founder or engineer call", "coding": "practical, often with your own AI tools, or a take-home", "AI-assisted coding": "often allowed", "system design": "the product’s real system", "project deep dive": "what you shipped", "values": "fit with a small team"},
    "Forward-deployed": {"screen": "recruiter call", "coding": "live coding, practical", "system design": "a customer’s system", "project deep dive": "customer-facing work", "values": "ownership, ambiguity", "case study": "decompose a vague customer problem"}}
PREP = {"screen": ["1.", "2.", "3.", "5.6"], "coding": ["5.3", "5.1"], "AI-assisted coding": ["5.4"], "ML depth": ["1.", "5.1"], "system design": ["3.10", "4.", "2.", "3."], "project deep dive": ["5.2", "5.5", "5.6"], "values": ["3.6", "3.9", "5.6"], "case study": ["4.1", "5.5"]}   # module ids; "1." means all of Volume 1
match = lambda t, p: t["module"] == p or (p.endswith(".") and t["module"].startswith(p))
if __name__ == "__main__":
    T = load(); page = {t["n"]: t for t in T}
    print(f"{'round':20}" + "".join(f"{c:>18}" for c in LOOPS) + f"{'book topics':>13}")
    for r in ROUNDS:
        n = sum(1 for t in T if any(match(t, p) for p in PREP[r]))
        print(f"{r:20}" + "".join(f"{'yes' if r in L else '·':>18}" for L in LOOPS.values()) + f"{n:13}")
    print("\nwhat is reported, by kind of company:")
    for c, L in LOOPS.items(): print(f"  {c}: " + "; ".join(f"{r}: {L[r]}" for r in ROUNDS if r in L))
    common = [r for r in ROUNDS if all(r in L for L in LOOPS.values())]
    print(f"\nrounds every kind of company runs: {', '.join(common)}; only some: {', '.join(r for r in ROUNDS if r not in common)}")
    print(f"this book: {len(T)} topics, {sum(t['page'] is not None for t in T)} with a page so far; modules 5.3 (coding rounds), 5.5 (portfolio projects) and 5.6 (interview practice) aim at rounds directly")
