# Purpose: the base model gets a new version. Do the old additions still fit? Three cases with our own model: the same base, slightly trained further, and a completely new one, each with the old additions, and then with retrained ones.
import torch
from adapters import CUST, Multi, base, right, train
if __name__ == "__main__":
    old = [train(base(), c) for c in CUST]; print("next token right in the customers' texts (mean of four)\nbase model                      | without | old additions | trained again")
    for tag, n in (("v1", "v1, the additions were made for it"), ("v1.1", "v1.1, trained a little further"), ("v2", "v2, completely new")):
        M = Multi(base(tag)); [M.put(i, a) for i, a in enumerate(old)]; m = lambda f: sum(f(i, c) for i, c in enumerate(CUST)) / 4; z, a = m(lambda i, c: right(M, -1, c)), m(lambda i, c: right(M, i, c)); [M.put(i, train(base(tag), c, tag=tag)) for i, c in enumerate(CUST)]; print(f"{n:31} | {z:7.0%} | {a:13.0%} | {m(lambda i, c: right(M, i, c)):.0%}")
