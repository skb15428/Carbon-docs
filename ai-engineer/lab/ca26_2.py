# Purpose: in every round all the cards have to add up their numbers. Within a server that's quick, between the racks slow. How should the adding be organised, and does it matter which 512 of 4,096 cards a job gets?
import math, random
IN, RACK, ACROSS = 450., 50., 50.          # GB/s per card: within a server (NVLink), to the nearest switch, across the hall (if the network isn't thinned out)
def ring(gb, n, speed, lat=5e-6): return 2 * (n - 1) / n * gb / speed + 2 * (n - 1) * lat          # each passes on a piece to his neighbour, twice round
def steps(gb, servers=512, per=8, thin=1., scattered=1.):          # first within the server, then card number k of every server with number k of all the others, then within the server again
    return 2 * (per - 1) / per * gb / IN + ring(gb / per, servers, ACROSS / thin / scattered)
def share(jobs=8, size=512, pods=8, how="lot", seed=0):          # 4,096 cards in 8 halls (pods) of 512; how many halls does a job lie in? the more, the more goes over the thin lines
    r = random.Random(seed); places = [p for p in range(pods) for _ in range(512)]; how == "lot" and r.shuffle(places); return sum(len(set(places[j * size:(j + 1) * size])) for j in range(jobs)) / jobs
if __name__ == "__main__":
    g = 140.; print("140 GB of gradients (70B in 2 bytes), 4,096 cards\n\nhow it's added up                                    | seconds per round"); [print(f"{n:53}| {t:.2f}") for n, t in (("everybody to one boss, he adds up", g * 4095 / ACROSS), ("one ring through all 4,096", ring(g, 4096, ACROSS)), ("server first, then 8 rings side by side, server", steps(g)), ("the same, lines between the halls thinned out 1:4", steps(g, thin=4)))]
    a, b = share(how="lot"), share(how="together"); near = steps(g, 64); far = steps(g, 64, thin=4 * (a - 1) / a); print(f"\na job with 512 cards, lines between halls thinned out 1:4\n   cards handed out by lot: spread over {a:.0f} halls → {far:.2f} s per round\n   all in one hall:         {b:.0f} hall          → {near:.2f} s per round"); work = 1.1; print(f"   with {work} s of calculating per round, half of the adding at the same time: {(work + far * .5) / (work + near * .5) - 1:+.0%} longer for the same training")
    print("\none of the 8 lines of a server is broken: this server adds up", f"{8 / 7:.0%}", "as long, and all 4,095 others wait for it")
