# churn.py: customers of the shop and whether they come back next month. Used by the pages 149 to 153. shift moves the world: "ads" = other people come, "rules" = the same people behave differently.
import numpy as np
NAMES = ["orders", "days_since", "spent", "returns", "calls", "age_months"]
def people(n, seed=0, ads=0., rules=0.):
    r = np.random.default_rng(seed); young = r.random(n) < .25 + ads * .55
    age = np.where(young, r.gamma(1.5, 2, n), r.gamma(4, 9, n)); orders = r.poisson(1 + age * .22); since = r.exponential(np.where(young, 25, 55)); spent = orders * r.gamma(3, 700, n); back = r.binomial(orders, .12); calls = r.poisson(.3 + back * .5)
    X = np.c_[orders, since, spent, back, calls, age]
    z = 1.3 - .035 * since * (1 - rules) + .16 * orders * (1 - .7 * rules) - .55 * back - .3 * calls + 1.2 * rules * (spent > 9000) - 1.1 * rules * (orders < 3) + (age < 6) * (1.6 * calls - 1.1)          # new customers who ring up are interested; old ones who ring up are annoyed
    return X, (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)          # 1 = comes back
