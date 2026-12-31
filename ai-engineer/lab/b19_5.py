# Purpose: turn measured speed into rupees, per million words and per answer, and see why how busy the machine is matters as much as how fast it is.
import os
from llama_cpp import Llama
from llmserve import prompt
import shop

HOUR = 7.5               # ₹ an hour for a 2-core, 8 GB cloud machine like this one (about $0.08): an assumption, check your own price
API_IN, API_OUT = 9, 45  # ₹ per million pieces for a small hosted model (this book's example prices)
served = {"one at a time": (4.3, 12.4), "8 seats": (26.2, 46.2)}   # pieces/s from the load test: at the last load that felt fast, and the most it ever served
per_m = lambda pieces_per_s: HOUR / (pieces_per_s * 3600) * 1e6

print("₹ per million pieces out | at the busiest load that felt fast | flat out (waits of 20 s+) | 30% of that load")
for name, (ok, top) in served.items():
    print(f" {name:23} | ₹{per_m(ok):5.0f}                             | ₹{per_m(top):5.0f}                    | ₹{per_m(ok*0.3):5.0f}")

vocab = Llama(f"{os.environ.get('LAB_MODELS','/home/claude/models')}/qwen3-0.6b-q4.gguf", vocab_only=True, verbose=False)
pin = sum(len(vocab.tokenize(prompt(q).encode(), special=True)) for q, *_ in shop.Q) / len(shop.Q)
api = (pin * API_IN + 32 * API_OUT) / 1e6
own = HOUR / (1.0 * 3600)                  # 8 seats at 1 user a second, the busiest load that still felt fast
print(f"\none answer: {pin:.0f} pieces in, 32 out")
print(f"  hosted small model: ₹{api*1000:.2f} per thousand answers")
print(f"  our 8 seats, kept at 1 user/s: ₹{own*1000:.2f} per thousand answers; at 0.3 users/s on average: ₹{own/0.3*1000:.2f}")
for gpu, price in (("H100", 359), ("H100 reserved", 198)):
    need = price / API_OUT * 1e6 / 3600
    print(f"  an {gpu} at ₹{price}/h beats ₹{API_OUT} per million only if it serves {need:,.0f} pieces a second, on average, all day")
