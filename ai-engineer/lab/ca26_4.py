# Purpose: the state of the training weighs 4.9 TB. Saving it far away takes minutes, and everybody waits. Three places instead of one: the memory of the neighbouring server, the disk of the server, the store in the cloud. What does that change if something breaks every ten hours?
import random
KIND = {"a card or a program": (.70, "neighbour"), "a whole server": (.25, "neighbour"), "a rack, a switch": (.045, "disk elsewhere"), "the whole hall": (.005, "cloud")}          # what breaks, how often, and from where the state can still be fetched
def run(plan, hours=24 * 90, mtbf=10.7, seed=0):          # plan: {place: (every … hours, everybody stands still for … h, fetching takes … h)}
    r = random.Random(seed); t = good = stop = lost = back = 0.; per = {k: v for k, v in plan.items()}
    while t < hours:
        f = r.expovariate(1 / mtbf); k = r.random(); s = 0.
        for name, (p, place) in KIND.items():
            s += p
            if k <= s: break
        order = ["neighbour", "disk elsewhere", "cloud"]; use = next(x for x in order[order.index(place):] + ["cloud"] if x in plan); every, _, fetch = plan[use]
        pause = sum(f / e * w for e, w, _ in plan.values()); since = r.random() * min(every, f); good += max(0., f - pause - since); stop += pause; lost += since; back += fetch + .05; t += f + fetch + .05          # .05: noticing it and starting again
    return good / t, stop / t, lost / t, back / t
if __name__ == "__main__":
    W = {"cloud, everybody waits, every 4 h": {"cloud": (4., .20, .35)}, "cloud, in the background, every 1 h": {"cloud": (1., .008, .35)}, "+ disk of another server, every 20 min": {"cloud": (1., .008, .35), "disk elsewhere": (1 / 3, .002, .08)}, "+ neighbour's memory, every 2 min": {"cloud": (2., .008, .35), "disk elsewhere": (.5, .002, .08), "neighbour": (1 / 30, .0002, .015)}}
    print("4,096 cards, 90 days, state 4.9 TB, something breaks every 10.7 hours\n\nplan                                    | useful | waiting to save | calculated for nothing | getting going again")
    for n, p in W.items(): R = [run(p, seed=s) for s in range(60)]; a, b, c, d = (sum(x) / 60 for x in zip(*R)); print(f"{n:40}| {a:6.1%} | {b:15.1%} | {c:22.1%} | {d:.1%}")
    print("\none per cent of 4,096 cards for 90 days at ₹198 an hour = ₹" + f"{4096 * 198 * 24 * 90 * .01:,.0f}")
