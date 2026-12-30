# Purpose: names out, answer in, names back in. For that the model has to pass on the placeholder untouched. Which kind survives best: [PERSON_1], a cryptic number, or simply another name? Really tried out with a small model, 24 letters each.
import re
from lab import chat
NAMES = ["Meera Kulkarni", "Imran Khan", "Leela Nair", "Ravi Bose", "Asha Rao", "Priya Menon"]; OTHER = ["Anita Desai", "Karim Sheikh", "Sonal Mehta", "Vikram Das", "Geeta Joshi", "Neha Pillai"]
ASK = ["Write one friendly sentence to {p} about the broken mixer {o}.", "Summarise in one sentence: {p} has waited two weeks for {o} and is angry.", "Write one sentence that tells the colleague Tom that {p} called because of {o}.", "Turn into one polite question to {p}: when can we collect {o}?"]
STYLES = {"[PERSON_1]": (lambda i: "[PERSON_1]", lambda i: "[ORDER_1]"), "a number: x7f3a": (lambda i: f"x7f{i}a", lambda i: f"q9c{i}e"), "another name": (lambda i: OTHER[i], lambda i: f"KV-{7000 + i}")}
def back(t, pairs):          # put the real ones in again; also if the model only took the surname or wrote it differently
    n = 0
    for fake, real in pairs:
        if fake in t: t = t.replace(fake, real); n += 1; continue
        core = re.sub(r"[\[\]]", "", fake).replace("_", "[ _]?"); u = re.sub(core, real, t, flags=re.I)
        if u != t: t = u; n += 1; continue
        a, b = (fake.split() + [""])[:2], (real.split() + [""])[:2]
        for x, y in zip(a[::-1], b[::-1]):
            if x and re.search(rf"\b{x}\b", t): t = re.sub(rf"\b{x}\b", y, t); n += 1; break
    return t, n
if __name__ == "__main__":
    print("placeholder      | person survived, exactly | after tidying up | order survived | example")
    for n, (fp, fo) in STYLES.items():
        exact = tidy = order = 0; ex = ""
        for i in range(24): p, o = fp(i % 6), fo(i % 6); a = chat([{"role": "user", "content": ASK[i // 6].format(p=p, o=o)}], 60, seed=i).strip(); real = [(p, NAMES[i % 6]), (o, f"KV-{2200 + i % 6}")]; exact += p in a; t, _ = back(a, real[:1]); tidy += any(w in t for w in NAMES[i % 6].split()); order += o in a; ex = ex or (a if p not in a else "")
        print(f"{n:17}| {exact:12} of 24 | {tidy:8} of 24 | {order:6} of 24 | {(ex or a)[:90]!r}")
