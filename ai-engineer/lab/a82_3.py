# Purpose: the window is full, something has to go. A long working session with 12 things the user said in passing ("only metric units", "the budget is 40,000"). Four ways of making it short: which of the 12 survive, and how many tokens are left?
import re, tiktoken
from lab import ask
from shop import DOCS
enc = tiktoken.get_encoding("o200k_base"); n = lambda t: len(enc.encode(t))
SAID = [("Plan the new brochure. It's for hotels, not for private customers.", "hotel"), ("The budget is 40,000 rupees, not more.", "40,?000"), ("Leave the WP-9 out, we're not selling it any longer.", "WP-?9"), ("Prices always including tax, please.", "tax"), ("I prefer A5, that fits into an envelope.", r"\bA5\b"), ("Priya does the photos, she's back on 14 July.", "Priya|14 July"), ("Don't write 'cheap' anywhere.", "cheap"), ("We print at Sai Press, they need the file as a PDF.", "Sai|PDF"), ("On the front I want the MX-410.", "MX-?410"), ("Marathi and English, both on one page.", "Marathi"), ("It has to be ready by 1 August.", "1 August|August 1|1st"), ("Use the old logo, the new one isn't approved yet.", "logo")]
NOISE = [f"Result of read_file({k}.md): {t[3]}" for k, t in list(DOCS.items())[:24]]
talk = []                                                                     # after each remark of the user two tool results, as in real life
for i, (s, _) in enumerate(SAID): talk += [("user", s), ("assistant", "Understood, I'll look at the material."), ("tool", NOISE[2 * i]), ("tool", NOISE[2 * i + 1])]
text = lambda T: "\n".join(f"{r}: {t}" for r, t in T); kept = lambda t: [bool(re.search(p, t, re.I)) for _, p in SAID]
def pieces(prompt, size=12): return "\n".join(ask(prompt + "\n\n" + text(talk[i:i + size]), max_tokens=160).strip() for i in range(0, len(talk), size))      # in pieces, because the tiny model can't take it all at once
ways = {"everything (window full)": text(talk), "only the last 12 messages": text(talk[-12:]), "“sum up the conversation”": pieces("Sum up this conversation in at most 80 words.") + "\n" + text(talk[-4:]),
        "“what did the user want?”": pieces("List every wish, limit and decision of the user, one line each. Leave out the tool results.") + "\n" + text(talk[-4:]), "drop old tool results only": text([x for i, x in enumerate(talk) if x[0] != "tool" or i >= len(talk) - 4]), "notes written while working": "Notes:\n" + "\n".join("- " + ask(f"Write down what the user just decided, in one short line.\n\nUser: {s}", max_tokens=30).strip().split("\n")[0] for s, _ in SAID) + "\n" + text(talk[-4:])}
if __name__ == "__main__":
    print(f"{'after compaction':28} tokens | of 12 things the user said | which ones (1 … 12)")
    for k, t in ways.items(): g = kept(t); print(f"{k:28} {n(t):6} | {sum(g):25} | {''.join('■' if x else '·' for x in g)}")
    print("\nnotes, first four lines:\n" + "\n".join(ways["notes written while working"].split("\n")[1:5]))
