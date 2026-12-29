# Purpose: did the model copy or write? We look for word-for-word overlaps between an answer and texts that belong to somebody, and check whether the licences of our data allow what we're doing.
import re
OWN = {"novel (protected)": "The old kettle sang on the stove while the rain counted the hours, and nobody in the house dared to say what everybody knew.", "handbook (ours)": "The device switches itself off as soon as the water boils. Never open the lid while it is running."}
def words(t): return re.findall(r"[a-z']+", t.lower())
def longest(a, b):          # longest run of the same words in both
    A, B, best, at = words(a), words(b), 0, 0; L = [0] * (len(B) + 1)
    for i, x in enumerate(A):
        new = [0] * (len(B) + 1)
        for j, y in enumerate(B): new[j + 1] = L[j] + 1 if x == y else 0; best, at = (new[j + 1], i) if new[j + 1] > best else (best, at)
        L = new
    return best, " ".join(A[at - best + 1:at + 1])
def look(answer, limit=8): return [(n, k, t) for n, d in OWN.items() for k, t in [longest(answer, d)] if k >= limit]
LICENCE = {"CC0": dict(train=True, sell=True, name=False), "CC BY": dict(train=True, sell=True, name=True), "CC BY-NC": dict(train=True, sell=False, name=True), "MIT (code)": dict(train=True, sell=True, name=True), "own customers' chats": dict(train="only with consent", sell="only with consent", name=False), "scraped, no licence": dict(train="ask a lawyer", sell="ask a lawyer", name=False), "output of another model": dict(train="look at its terms", sell="look at its terms", name=False)}
if __name__ == "__main__":
    for a in ("Boil water, then listen: the kettle sang while rain fell outside.", "The old kettle sang on the stove while the rain counted the hours, she thought.", "It switches itself off as soon as the water boils. Never open the lid while it is running."): h = look(a); print(f"“{a}”\n   → {'; '.join(f'{k} words in a row from: {n}' for n, k, _ in h) or 'nothing copied (longest run ' + str(max(longest(a, d)[0] for d in OWN.values())) + ' words)'}")
    print("\nlicence of the data      | train on it?      | sell the product? | name the author?"); [print(f"{n:24} | {str(v['train']).replace('True', 'yes'):17} | {str(v['sell']).replace('True', 'yes').replace('False', 'NO'):17} | {'yes' if v['name'] else 'no'}") for n, v in LICENCE.items()]
