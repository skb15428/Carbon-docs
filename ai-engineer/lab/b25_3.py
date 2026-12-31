# Purpose: measure the speed-up: the same 30 steps on one core, on two cores in one process, and on two processes with DDP and FSDP, plus how long sending the gradients takes. Here the “devices” are CPU cores, so the numbers show the method, not GPU speeds.
import json, os, subprocess, time
import torch, torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from torch.distributed.fsdp import fully_shard
from b6_1 import Batches
from b6_2 import GPT, Config
from b25_1 import C, B
STEPS = 30
def timed(m, rank=0, world=1):
    o = torch.optim.AdamW(m.parameters(), 3e-3); data = Batches("train", C["T"], B, seed=1)
    for k in range(STEPS + 5):
        if k == 5: t0 = time.perf_counter()                                    # 5 warm-up steps first
        x, y = data(); x, y = x[rank * B // world:(rank + 1) * B // world], y[rank * B // world:(rank + 1) * B // world]
        _, L = m(x, y); o.zero_grad(); L.backward(); o.step()
    return (time.perf_counter() - t0) / STEPS
if __name__ == "__main__" and "RANK" not in os.environ:
    res = {}
    for threads in (1, 2): torch.set_num_threads(threads); torch.manual_seed(0); res[f"1 process, {threads} core{'s' if threads > 1 else ''}"] = timed(GPT(Config(**C)))
    for mode in ("ddp", "fsdp"):
        out = subprocess.run(["torchrun", "--nproc_per_node", "2", "--master_addr", "127.0.0.1", "--master_port", "29513", __file__], capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "1", "MODE": mode})
        r = json.loads(out.stdout.strip().splitlines()[-1]); res[f"2 processes, {mode.upper()}"] = r["step"]; comm = r["comm"]
    base = res["1 process, 1 core"]
    print(f"{'':24} | one step | pieces/s | speed-up vs 1 core")
    for k, s in res.items(): print(f"{k:24} | {s * 1000:6.0f} ms | {B * C['T'] / s:8,.0f} | {base / s:5.2f}×")
    print(f"\nsending 3.8 MB of gradients between the two processes (all-reduce): {comm * 1000:.0f} ms a step, {comm / res['2 processes, DDP']:.0%} of a DDP step")
    print(f"between these two processes about {3.8 * 2 / 1024 / comm:.1f} GB/s; GPUs joined by NVLink move hundreds of GB/s")
elif __name__ == "__main__":
    dist.init_process_group("gloo"); rank, world = dist.get_rank(), dist.get_world_size(); torch.manual_seed(0); m = GPT(Config(**C))
    if os.environ["MODE"] == "ddp": m = DDP(m)
    else:
        for b in m.blocks: fully_shard(b)
        fully_shard(m)
    step = timed(m, rank, world)
    g = torch.zeros(sum(p.numel() for p in GPT(Config(**C)).parameters())); dist.all_reduce(g); t0 = time.perf_counter()
    for _ in range(10): dist.all_reduce(g)
    comm = (time.perf_counter() - t0) / 10
    if rank == 0: print(json.dumps({"step": step, "comm": comm}))
    dist.destroy_process_group()
