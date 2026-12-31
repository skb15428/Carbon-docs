# Purpose: then FSDP: each process keeps only half of the weights, gradients and optimiser memories, and fetches the other half just when a block needs it. Same training as DDP, half the memory per process.
import json, os, subprocess
import torch, torch.distributed as dist
from torch.distributed.fsdp import fully_shard
from b6_1 import Batches
from b6_2 import GPT, Config
from b25_1 import C, B, STEPS, train

if __name__ == "__main__" and "RANK" not in os.environ:
    torch.set_num_threads(1); _, l1, _ = train()
    out = subprocess.run(["torchrun", "--nproc_per_node", "2", "--master_addr", "127.0.0.1", "--master_port", "29512", __file__], capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
    r = json.loads(out.stdout.strip().splitlines()[-1])
    print(f"one process:          loss {l1[0]:.3f} → {l1[-1]:.4f}")
    print(f"two processes, FSDP:  loss {r['loss'][0]:.3f} → {r['loss'][-1]:.4f}  (largest step-by-step difference {max(abs(a - b) for a, b in zip(l1, r['loss'])):.1e})")
    print(f"\nnumbers kept by each process:   {'':10}DDP          FSDP")
    full = r["total"]
    for what, mult in (("weights", 1), ("gradients", 1), ("AdamW’s two memories", 2)):
        print(f"  {what:28} {full * mult * 4 / 2**20:8.1f} MB  {r['mine'] * mult * 4 / 2**20:8.1f} MB")
    print(f"  together                     {full * 16 / 2**20:8.1f} MB  {r['mine'] * 16 / 2**20:8.1f} MB   (each process holds {r['mine'] / full:.0%})")
    n = 7e9; print(f"\nfor 7 billion numbers in 32 bits on 8 GPUs: DDP needs {n * 16 / 1e9:.0f} GB on every GPU, FSDP {n * 16 / 8 / 1e9:.0f} GB (before activations)")
elif __name__ == "__main__":
    dist.init_process_group("gloo"); rank, world = dist.get_rank(), dist.get_world_size()
    torch.manual_seed(0); m = GPT(Config(**C)); total = sum(p.numel() for p in m.parameters())
    for b in m.blocks: fully_shard(b)                                          # each block in its own shard group: gathered just before it runs
    fully_shard(m)
    mine = sum(p.to_local().numel() for p in m.parameters())
    o = torch.optim.AdamW(m.parameters(), 3e-3); data = Batches("train", C["T"], B, seed=1); losses = []
    for _ in range(STEPS):
        x, y = data(); x, y = x[rank * B // world:(rank + 1) * B // world], y[rank * B // world:(rank + 1) * B // world]
        _, L = m(x, y); o.zero_grad(); L.backward(); o.step(); L = L.detach(); dist.all_reduce(L); losses.append((L / world).item())
    if rank == 0: print(json.dumps({"loss": losses, "total": total, "mine": mine}))
    dist.destroy_process_group()
