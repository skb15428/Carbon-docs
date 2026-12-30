# Purpose: every day new films come. If you never show them you'll never find out which are good. If you show them all it costs clicks. How much do you try out, with whom, and what does it bring after three months?
import numpy as np
def site(way, glance=True, days=90, slots=20_000, new=300, seed=0):          # a day: 20,000 shown places, 300 new films, each with a hidden value (how many of 100 are glad about it); a film ages: after three weeks hardly anybody wants it
    r = np.random.default_rng(seed); true = np.zeros(0); born = np.zeros(0); yes = np.zeros(0); n = np.zeros(0); guess = np.zeros(0); total = []; tried = 0.
    for d in range(days):
        t = r.beta(2, 38, new); true = np.r_[true, t]; born = np.r_[born, np.full(new, d)]; yes = np.r_[yes, np.zeros(new)]; n = np.r_[n, np.zeros(new)]; guess = np.r_[guess, np.clip(.05 + (.45 * (t - .05) + .018 * r.normal(size=new)) * glance, .005, .3)]; age = np.exp(-(d - born) / 12); live = age > .05
        a = 60.; m = (yes + a * guess) / (n + a); s = np.sqrt(m * (1 - m) / (n + a)); show = np.zeros(len(true)); per = 400          # a: the first glance is worth 60 viewers
        if way == "only what's proved": P = np.where(n > 0, yes / np.maximum(n, 1), .0) * age * live; L = np.argsort(-P)[:slots // per]; show[L] = per; miss = np.where((n == 0) & live)[0][:10]; show[miss] += 100
        elif way == "guess + counting": L = np.argsort(-m * age * live)[:slots // per]; show[L] = per
        elif way == "5% of the places for new ones, by lot": F = np.where((n < 200) & live)[0]; x = r.choice(F, min(len(F), 10), replace=False); show[x] += slots * .05 / len(x); L = np.argsort(-m * age * live)[:slots // per]; show[L] += per * .95
        else:          # each hundred places: draw a possible value for every film, the largest one is shown (Thompson); at most 400 a day per film here too
            for _ in range(slots // 100): P = np.where(show < per, np.maximum(r.normal(m, s), 0) * age * live, -1); show[P.argmax()] += 100
        k = r.binomial(show.astype(int), np.clip(true * age, 0, 1)); yes += k / np.maximum(age, .05); n += show; total.append(k.sum() / show.sum()); tried += show[(d - born) < 3].sum() / show.sum() / days
    best = np.argsort(-true)[:int(len(true) * .02)]; return np.mean(total[:14]), np.mean(total[-30:]), (n[best] >= 1000).mean(), tried
if __name__ == "__main__":
    print("90 days, 300 new films a day. glad per 100 shown places in the last month, share of the best 2% that were found\n\nway                                  | with a first glance at the film | without, nothing known | places for films under three days")
    for w in ("only what's proved", "guess + counting", "5% of the places for new ones, by lot", "possible values (Thompson)"): A, B = (np.mean([site(w, g, seed=s) for s in range(6)], 0) for g in (True, False)); print(f"{w:37}| {A[1]:15.2%}, found {A[2]:4.0%} | {B[1]:9.2%}, found {B[2]:3.0%} | {A[3]:.0%}")
