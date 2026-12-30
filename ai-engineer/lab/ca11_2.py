# Purpose: six helpers get tasks. Once vaguely (“find out about the towns”), once with clear borders. How many pages are read twice, and how many cells of the table are full in the end? Really searched in the invented web. And what does it cost if all of it goes into ONE conversation instead?
import numpy as np
from cityweb import THING, TOWN, index, pages, search
VAGUE = ["Find out which town is good for a new shop.", "Research the towns for a kitchenware shop.", "Collect facts about possible towns.", "What should one know about the towns before opening a shop?", "Compare the towns for the shop.", "Look for information on shop locations in the towns."]
def work(tasks, P, V, per):          # per: how many pages each helper reads
    read = [[p for q in qs for p in search(q, P, V, per // len(qs))] for qs in tasks]; ids = [p["id"] for R in read for p in R]; return ids, {c for R in read for p in R for c in p["says"]}
if __name__ == "__main__":
    P = pages(); V = index(P); G = [list(THING)[i] for i in range(6)]; clear = [[THING[g][3].format(t=t) for t in TOWN] for g in G]
    print("60 cells, 6 helpers, 40 pages each\n\ntasks                                   | pages read | of them different | cells with at least one statement")
    for n, T in (("vague, everybody the same kind", [[v] for v in VAGUE]), ("one helper per thing, by town", clear)): ids, C = work(T, P, V, 40); print(f"{n:39} | {len(ids):10} | {len(set(ids)):17} | {len(C)} of 60")
    page, note = 1500, 60; n = 240; one = sum(4000 + i * page for i in range(n)) + n * note; many = 6 * (sum(3000 + i * page for i in range(40)) + 40 * note) + 6 * 40 * note + 4000; keep = 6 * 40 * (3000 + page + 20 * note) + 6 * 40 * note + 4000
    print(f"\ntokens read for 240 pages of 1,500 each: one conversation {one / 1e6:.1f} million (and it doesn't even fit), six helpers {many / 1e6:.1f}, six helpers that only keep notes {keep / 1e6:.2f}")
