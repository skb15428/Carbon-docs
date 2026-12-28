# Purpose: throughput and goodput. The same server gets more and more people. How many tokens per second does it write, and how many of these reach people who were served quickly enough (first token within 1 second, then at least 20 tokens a second)? From a certain point on it writes more and more for people who've long since been annoyed.
from gpusim import report, run, work
if __name__ == "__main__":
    print("70B model on 2 × H100 (simulated), questions around 800 tokens, answers around 200\npeople/s | first token: middle, slowest 5% | per token | tokens/s written | of these in time | people served in time")
    for r in (.5, 1, 2, 3, 4, 5, 6, 8): q = report(run(work(r, 240, 1), until=300), 240); print(f"{r:8} | {q['ttft']:14.2f} s, {q['ttft95']:9.2f} s | {q['tpot'] * 1000:6.0f} ms | {q['tps']:16,.0f} | {q['good']:16,.0f} | {q['ok'] * q['n'] / q['all']:.0%}")
