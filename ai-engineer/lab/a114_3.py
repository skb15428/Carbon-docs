# Purpose: a few servers stand ready with everything loaded (warm pool): how many, and what does it cost? The same morning as before, with 0 to 4 warm spare servers that jump in within 20 seconds.
from a114_2 import SIGNALS, play
f = SIGNALS["people in the house ÷ 24 per server"]
if __name__ == "__main__":
    print("warm spares | wait more than 2 s | server hours (with the spares) | ₹ at 718 per server hour")
    for w in range(5): a, b = play(f, warm=w); print(f"{w:11} | {a:18.1%} | {b:30.1f} | {b * 718:,.0f}")
    print("\ncheaper spares: keep the weights in normal memory and let something else calculate on the card (evals, embeddings) until it's needed: then a spare only costs the interruption")
