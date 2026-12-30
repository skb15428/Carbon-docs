# market.py: a kitchen shop with 800 products, 4,000 customers and their true tastes, which the recommender never gets to see. Used by the pages 154 and by the case studies about recommendation.
import numpy as np
KIND = ["kettle", "toaster", "mixer", "pan", "wok", "knife", "chopping board", "coffee machine", "tea pot", "baking tin", "rolling pin", "kitchen scale", "rice cooker", "pressure cooker", "grater", "juicer", "blender", "oven glove", "spice rack", "water filter"]
STYLE = {"steel": 0, "copper": 1, "retro red": 2, "matt black": 3, "bamboo": 4, "pastel": 5}; USE = {"for one person": 0, "for large families": 1, "for professionals": 2, "for camping": 3, "for beginners": 4}
class Market:
    def __init__(s, users=4000, items=800, seed=0):
        r = s.r = np.random.default_rng(seed); s.U, s.I = users, items; K, St, Us = 20, 6, 5; s.kind, s.style, s.use = r.integers(0, K, items), r.integers(0, St, items), r.integers(0, Us, items); area = r.normal(size=(K, 5)); s.text = [f"{list(STYLE)[b]} {KIND[a]} {list(USE)[c]}" for a, b, c in zip(s.kind, s.style, s.use)]
        s.V = np.c_[area[s.kind] * .8, np.eye(6)[s.style] * 1.5, np.eye(5)[s.use] * 1.5] + r.normal(0, .12, (items, 16)); s.P = np.c_[r.normal(size=(users, 5)) * .8, r.normal(size=(users, 11)) * 1.1]; s.fame = r.normal(0, .7, items); s.like = s.P @ s.V.T + s.fame          # what each customer thinks of each product
    def buys(s, per=30, seed=1, notice=1.):          # what's been bought in the past: taste, but also what was well known at the time
        r = np.random.default_rng(seed); G = s.like + notice * s.fame + r.gumbel(size=s.like.shape) ; return np.argsort(-G, 1)[:, :per]
    def joy(s, shown): return np.take_along_axis(s.like, shown, 1).mean()          # how much people like what they're shown, on average
def split(B, k=4): return B[:, ::1][:, k:], B[:, :k]          # the rest to learn from, k purchases per customer as the exam
def recall(top, test): return np.mean([len(set(a) & set(b)) / len(b) for a, b in zip(top, test)])
def shuffled(B, seed=2): r = np.random.default_rng(seed); return np.array([r.permutation(b) for b in B])
