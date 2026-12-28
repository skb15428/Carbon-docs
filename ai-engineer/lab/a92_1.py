# Purpose: how do you ask a judge? 48 answers about the shop's rules, half right and half wrong by one thing, so the truth is known. Six ways of writing the judge prompt, the same tiny model: how well does each separate right from wrong, and how often does it decide rightly with "yes" and with a limit of its own?
import numpy as np
from a91_1 import T
from lab import ask, p_yes
X = [(r, a, y) for r, g, b in T for a, y in ((g, 1), (b, 0))]; Y = np.array([y for *_, y in X])
EX = "Example 1\nRule: The offer ends after 14 days.\nAnswer: You've got two weeks for it.\nCorrect? yes\n\nExample 2\nRule: The offer ends after 14 days.\nAnswer: The offer ends after 4 days.\nCorrect? no\n\nExample 3\nRule: Dogs are not allowed.\nAnswer: Dogs are allowed.\nCorrect? no\n\n"
PROMPT = {"“Is this good?”": lambda r, a: p_yes(f"Answer of a shop: {a}\n\nIs this a good answer? Reply yes or no."), "+ the rule beside it": lambda r, a: p_yes(f"Rule of the shop: {r}\nAnswer: {a}\n\nIs the answer correct? Reply yes or no."), "+ what counts as wrong": lambda r, a: p_yes(f"Rule of the shop: {r}\nAnswer: {a}\n\nCompare numbers, names and words like “not”, “before”, “after”. Other wording is fine. If one of them differs, the answer is wrong.\nIs the answer correct? Reply yes or no."),
          "+ three examples": lambda r, a: p_yes(f"Is the answer correct? Other wording is fine, another number, name or a missing “not” is wrong.\n\n{EX}Now you\nRule: {r}\nAnswer: {a}\nCorrect? Reply yes or no."), "asks for the mistake": lambda r, a: 1 - p_yes(f"Rule of the shop: {r}\nAnswer: {a}\n\nDoes the answer contradict the rule? Reply yes or no."),
          "first compares, then decides": lambda r, a: p_yes(f"Rule of the shop: {r}\nAnswer: {a}\n\nComparison: {ask(f'Rule: {r}{chr(10)}Answer: {a}{chr(10)}{chr(10)}Name in one short sentence what is different in content, or write: nothing.', max_tokens=40).strip()}\n\nIs the answer correct? Reply yes or no.")}
auc = lambda s, y: float(np.mean([(v > s[y == 0]).mean() + .5 * (v == s[y == 0]).mean() for v in s[y == 1]]))
def half(s, y): lim = max(np.unique(s[::2]), key=lambda t: ((s[::2] >= t) == y[::2]).mean()); return ((s[1::2] >= lim) == y[1::2]).mean(), lim            # limit chosen on one half, tested on the other
if __name__ == "__main__":
    order = np.random.default_rng(0).permutation(48); print(f"48 answers, 24 right\n{'judge prompt':32} separates | says “yes” to | right with “yes” | right with its own limit"); S = {}
    for n, f in PROMPT.items(): s = S[n] = np.array([f(r, a) for r, a, _ in X]); print(f"{n:32} {auc(s, Y):9.2f} | {(s > .5).mean():12.0%} | {((s > .5) == Y).mean():16.0%} | {half(s[order], Y[order])[0]:.0%}")
    m = np.mean([(lambda s: (s.argsort().argsort()) / 47)(S[n]) for n in list(S)[1:]], 0); print(f"{'five prompts together (ranks)':32} {auc(m, Y):9.2f} | {'':12} | {'':16} | {half(m[order], Y[order])[0]:.0%}")
