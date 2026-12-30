# Purpose: the customer's security team sends 180 questions. The same as last time in other words. We answer from a sheet of checked facts, with proof and date; what isn't there or is too old goes to a person. No guessing: a wrong yes is in the contract later.
import re; from datetime import date
FACTS = [("where are the data stored", "Mumbai region, nothing leaves India", "hosting.pdf", date(2026, 11, 2)), ("are data encrypted at rest and on the way", "AES-256 and TLS 1.3", "crypto.pdf", date(2026, 10, 20)), ("does the model provider train on our data", "No, contract point 7; kept 30 days at most", "dpa.pdf", date(2026, 9, 1)), ("how long are logs and chats kept", "30 days, then deleted", "retention.pdf", date(2025, 8, 4)), ("who can sign in single sign-on roles", "SSO with SAML, four roles", "access.pdf", date(2026, 12, 1)), ("last penetration test", "October 2026, no open high finds", "pentest.pdf", date(2026, 10, 28))]
STOP = set("the a an is are do does you your our we in on at of and or to be for with how what which who when can".split()); SAME = dict(saved="stored", kept="stored", located="where", learn="train", training="train", used="train", information="data", login="sign", pen="penetration", deleted="long", retention="long")
words = lambda s: {SAME.get(w, w) for w in re.findall(r"[a-z]+", s.lower())} - STOP
def answer(q, today=date(2026, 12, 30)):
    s, f = max((len(words(q) & words(f[0])) / len(words(q) | words(f[0])), f) for f in FACTS)
    if s < .25: return "person", "nothing on file", None
    return ("person", "older than a year: check again", f) if (today - f[3]).days > 365 else ("ready", f"{f[1]}  [{f[2]}, {f[3]:%b %Y}]", f)
if __name__ == "__main__":
    Q = ["Where is our information stored?", "Will the provider use our data for training?", "Are data encrypted on the way?", "When was the last pen test?", "How long do you keep logs?", "Do you have a cyber insurance?", "Which roles exist at login?"]; R = [(q, *answer(q)[:2]) for q in Q]
    [print(f"{k:6} {q:45} {a}") for q, k, a in R]; r = sum(k == "ready" for _, k, _ in R); print(f"\n{r} of {len(Q)} ready with proof, {len(Q) - r} for a person. With 180 questions at 6 minutes each: {180 * 6 / 60:.0f} hours, now {180 * (1 - r / len(Q)) * 6 / 60 + 180 * r / len(Q) / 60:.0f} (one minute to check each)")
