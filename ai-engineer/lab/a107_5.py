# Purpose: turning the three dials of vLLM: people at the same time (max_num_seqs), tokens per round (max_num_batched_tokens), share of the memory (gpu_memory_utilization). One dial at a time, the same people each time. Which one brings what, and which one hurts?
from gpusim import GPU, report, run, work
def show(n, rate=3.8, room=70., **k): q = report(run(work(rate, 200, 4), GPU(room=room), until=320, **k), 200); print(f"{n:38} | {q['ttft95']:6.2f} s | {q['tpot95'] * 1000:4.0f} ms | {q['stall'] * 1000:5.0f} ms | {q['good']:5.0f} | {q['ok'] * q['n'] / q['all']:.0%}")
if __name__ == "__main__":
    print("3.8 people per second, 70B model on 2 × H100; slowest 5%\n" + f"{'setting':38} | first    | per tok | longest | good  | in time\n{'':38} | token    |         | gap     | tok/s |")
    show("people 256, tokens per round 2,048", batch=256, chunk=2048); print("one dial: people"); [show(f"  max_num_seqs = {b}", batch=b, chunk=2048) for b in (16, 32, 64)]
    print("one dial: tokens per round"); [show(f"  max_num_batched_tokens = {c or 'no limit'}", batch=256, chunk=c) for c in (256, 512, 8192, None)]
    print("one dial: memory for notes"); [show(f"  gpu_memory_utilization = {u}", batch=256, chunk=2048, room=160 * u - 74) for u in (.95, .7, .6, .55)]
