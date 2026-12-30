# tube.py: a small invented film site. Viewers with hidden tastes, films with a subject, a hidden quality and a cover that promises more or less. Because we made up the world we know what each viewer really gets out of a film, and can check what a recommender gets right.
import numpy as np
SUB = "cooking cricket chess trains gardening guitar maths fitness makeup phones history comedy travel cars birds drawing coding fishing dance news".split()
sig = lambda x: 1 / (1 + np.exp(-x)); unit = lambda X: X / np.linalg.norm(X, axis=-1, keepdims=True)
class World:
    def __init__(s, nu=3000, ni=6000, d=10, seed=0):
        r = s.r = np.random.default_rng(seed); s.nu, s.ni, s.T = nu, ni, unit(r.normal(size=(20, d))); p = 1 / np.arange(1, 21) ** .5; s.sub = r.choice(20, ni, p=p / p.sum())
        s.I = unit(s.T[s.sub] + .45 * r.normal(size=(ni, d)) / d ** .5 * 2); W = r.dirichlet(np.full(20, .18), nu); s.taste = W; s.U = unit(W @ s.T + .12 * r.normal(size=(nu, d)))
        s.quality = r.normal(size=ni); s.loud = r.exponential(1., ni) * (r.random(ni) < .35); s.minutes = np.clip(np.exp(r.normal(2., .8, ni)), .5, 90); s.seen = unit(s.I @ r.normal(size=(d, 24)) + .5 * r.normal(size=(ni, 24)))          # seen: what a program can read off title, sound and pictures; quality isn't in it
        s.known = np.exp(r.normal(0, 1.1, ni))          # how well known it already is
    def fit(s, u, i): return (s.U[u] * s.I[i]).sum(-1)
    def p_click(s, u, i): return sig(-3.4 + 4.0 * s.fit(u, i) + .6 * s.loud[i])          # the cover is what's clicked on
    def part(s, u, i): return sig(-1.0 + 2.6 * s.fit(u, i) + .8 * s.quality[i] - .8 * s.loud[i])          # what share of it is watched: here quality counts, and a broken promise costs
    def glad(s, u, i): return sig(-2.2 + 3.0 * s.fit(u, i) + 1.0 * s.quality[i] - 1.1 * s.loud[i])          # would he say afterwards “that was worth my time”?
