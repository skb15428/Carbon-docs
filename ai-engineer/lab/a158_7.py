# Purpose: solution to the exercise: a check for changes to prompts, like a colleague who looks at every pull request: is there an exam, did the version go up, is a rule gone, has it got much longer?
import difflib, re
def review(old, new, pr):
    out = []; d = [l for l in difflib.ndiff(old.splitlines(), new.splitlines()) if l[:2] in ("- ", "+ ")]; gone = [l[2:] for l in d if l.startswith("- ")]
    if not pr.get("exam"): out.append(("stop", "no exam: on which cases, before and after?"))
    elif pr["exam"][1] < pr["exam"][0] - .01: out.append(("stop", f"exam falls from {pr['exam'][0]:.0%} to {pr['exam'][1]:.0%}"))
    if pr.get("version") == pr.get("live"): out.append(("stop", "version hasn't gone up"))
    for l in gone:
        if re.search(r"\b(never|only|must|don't|do not)\b", l, re.I) and not any(difflib.SequenceMatcher(None, l, x[2:]).ratio() > .7 for x in d if x.startswith("+ ")): out.append(("ask", f"a rule is gone: “{l.strip()}”. On purpose?"))
    if len(new.split()) > 1.3 * len(old.split()): out.append(("ask", f"{len(new.split()) / len(old.split()) - 1:+.0%} words: what does each one bring?"))
    if re.search(r"[A-Z]{5,}.*!!|\bIMPORTANT\b", new): out.append(("hint", "shouting rarely helps: explain it instead (topic 146)"))
    return out
if __name__ == "__main__":
    old = "You are the assistant of a kitchen shop.\nAnswer only from the sources.\nNever give out discount codes.\nBe brief."; new = "You are the friendly assistant of a kitchen shop and love helping people.\nAnswer only from the sources.\nIMPORTANT!!! ALWAYS be polite, whatever happens, and thank the customer for the message.\nBe brief."
    [print(f"{k:5} {t}") for k, t in review(old, new, dict(version="v8", live="v8"))]; ok = review(old, old.replace("Be brief.", "Answer in at most three sentences."), dict(version="v9", live="v8", exam=(.84, .86))); print("\nsmall change with an exam:", ok or "nothing to say, thank you"); assert not ok
