# steps.py: the steps of a shop assistant with typical times (median and spread), for trying out orders, deadlines and second attempts. Used by page 121.
import numpy as np
STEP = {"check input": (.25, .35), "rewrite question": (.60, .40), "embed": (.02, .30), "search": (.04, .50), "rerank": (.12, .30), "first token": (.55, .55), "write 250 tokens": (3.75, .15), "check output": (.30, .35)}          # seconds: median, spread (sigma of the logarithm)
def draw(name, r, n=None): m, s = STEP[name]; x = m * np.exp(s * r.standard_normal(n)); slow = r.random(n) < .02; return np.where(slow, x * 4, x)          # 2 of 100 calls are four times as slow: a busy server, a lost packet
