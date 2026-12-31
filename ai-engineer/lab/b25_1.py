# Purpose: the same small model with DDP: two processes (here 2 CPU cores, normally 2 GPUs) each train on half of every batch; DDP adds up their gradients so both keep identical weights. Checked against one process that sees the whole batch.
import json, os, subprocess, sys, time
import torch, torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from b6_1 import Batches
from b6_2 import GPT, Config
C = dict(D=128, H=4, G=2, L=4, T=64, drop=0.); B, STEPS = 32, 30            # 1 million numbers; a global batch of 32 windows

def train(world=1, rank=0, steps=STEPS):
    torch.manual_seed(0); m = GPT(Config(**C))                                 # same seed: every process starts from the same weights
    if world > 1: m = DDP(m)
    o = torch.optim.AdamW(m.parameters(), 3e-3); data = Batches("train", C["T"], B, seed=1); losses = []; t0 = time.perf_counter()
    for _ in range(steps):
        x, y = data(); x, y = x[rank * B // world:(rank + 1) * B // world], y[rank * B // world:(rank + 1) * B // world]   # my half of the same global batch
        _, L = m(x, y); o.zero_grad(); L.backward(); o.step()                # backward() also averages the gradients across processes
        if world > 1: L = L.detach(); dist.all_reduce(L); L /= world
        losses.append(L.item())
    return (m.module if world > 1 else m), losses, time.perf_counter() - t0

if __name__ == "__main__" and "RANK" not in os.environ:                       # the launcher: one plain run, then two processes with torchrun
    torch.set_num_threads(1); one, l1, s1 = train()
    out = subprocess.run(["torchrun", "--nproc_per_node", "2", "--master_addr", "127.0.0.1", "--master_port", "29511", __file__], capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
    r = json.loads(out.stdout.strip().splitlines()[-1])
    w1 = torch.cat([p.detach().flatten() for p in one.parameters()]); w2 = torch.load("/tmp/b25_ddp.pt")
    print(f"one process, batch 32:       loss {l1[0]:.3f} → {l1[-1]:.3f}")
    print(f"two processes, 16 each, DDP: loss {r['loss'][0]:.3f} → {r['loss'][-1]:.3f}")
    print(f"after {STEPS} steps the weights of the two processes differ by {r['between']:.1e}: DDP keeps them identical")
    print(f"and the DDP weights differ from the one-process run by at most {(w1 - w2).abs().max():.1e} (rounding in the sums)")
    print(f"gradients sent between processes each step: {r['grad_mb']:.1f} MB (all of them, in buckets of 25 MB)")
elif __name__ == "__main__":                                                   # each worker, started by torchrun
    dist.init_process_group("gloo"); rank, world = dist.get_rank(), dist.get_world_size()
    m, losses, s = train(world, rank)
    w = torch.cat([p.detach().flatten() for p in m.parameters()]); other = w.clone(); dist.broadcast(other, 1)
    if rank == 0:
        torch.save(w, "/tmp/b25_ddp.pt")
        print(json.dumps({"loss": losses, "between": (w - other).abs().max().item(), "grad_mb": sum(p.numel() for p in m.parameters()) * 4 / 2**20}))
    dist.destroy_process_group()
