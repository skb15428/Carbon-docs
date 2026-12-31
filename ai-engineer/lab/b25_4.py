# Purpose: save, kill and resume a run: two DDP processes save a checkpoint every 20 steps; at step 50 one of them is killed, which stops the whole job. The job is started again (as a cluster scheduler would), carries on from step 40, and is compared with a run that was never interrupted.
import json, os, signal, subprocess, time
import torch, torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from b6_1 import Batches
from b6_2 import GPT, Config
from b25_1 import C, B
STEPS, EVERY, CK = 100, 20, "/tmp/b25_ck.pt"
def launch(kill, tries=3):
    """Start the job; if it dies, start it again, up to 3 times: what Slurm or Kubernetes does with a failed job."""
    if os.path.exists(CK): os.remove(CK)
    t0, lines, codes = time.time(), [], []
    for attempt in range(tries):
        out = subprocess.run(["torchrun", "--nproc_per_node", "2", "--master_addr", "127.0.0.1", "--master_port", str(29540 + 10 * kill + attempt), __file__],
                             capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "1", "KILL": "1" if kill else "0", "ATTEMPT": str(attempt)})
        lines += [json.loads(l) for l in out.stdout.splitlines() if l.startswith("{")]; codes.append(out.returncode)
        if out.returncode == 0: break
    return lines, time.time() - t0, codes
if __name__ == "__main__" and "RANK" not in os.environ:
    ref, t_ref, _ = launch(kill=False); w_ref = torch.load("/tmp/b25_final.pt")
    got, t_kill, codes = launch(kill=True); w = torch.load("/tmp/b25_final.pt")
    for e in got: print(f"  job {e['attempt'] + 1}: {e['what']}")
    print(f"exit codes of the jobs: {codes}  (1: one process died, so the whole job stopped)")
    print(f"final weights compared with the run that was never stopped: largest difference {(w - w_ref).abs().max():.1e}")
    print(f"steps done twice: {50 - 40}; wall time {t_ref:.0f} s uninterrupted, {t_kill:.0f} s with the crash and the new start")
elif __name__ == "__main__":
    dist.init_process_group("gloo"); rank, world = dist.get_rank(), dist.get_world_size(); attempt = int(os.environ["ATTEMPT"])
    torch.manual_seed(0); m = DDP(GPT(Config(**C))); o = torch.optim.AdamW(m.parameters(), 3e-3); data = Batches("train", C["T"], B, seed=1); start = 0
    if os.path.exists(CK):                                                       # resume: weights, optimiser, step, and where the data stream was
        ck = torch.load(CK, weights_only=False); m.module.load_state_dict(ck["model"]); o.load_state_dict(ck["opt"]); data.g.set_state(ck["data"]); torch.set_rng_state(ck["rng"]); start = ck["step"]
        if rank == 0: print(json.dumps({"attempt": attempt, "what": f"found the checkpoint of step {start}, carrying on"}), flush=True)
    for k in range(start, STEPS):
        if os.environ["KILL"] == "1" and attempt == 0 and k == 50 and rank == 1:
            print(json.dumps({"attempt": attempt, "what": "process 1 killed at step 50"}), flush=True); os.kill(os.getpid(), signal.SIGKILL)
        x, y = data(); x, y = x[rank * B // world:(rank + 1) * B // world], y[rank * B // world:(rank + 1) * B // world]
        _, L = m(x, y); o.zero_grad(); L.backward(); o.step()
        if (k + 1) % EVERY == 0 and rank == 0:                                   # one process writes; to a new file first, then renamed, so a crash can't leave half a file
            torch.save({"model": m.module.state_dict(), "opt": o.state_dict(), "data": data.g.get_state(), "rng": torch.get_rng_state(), "step": k + 1}, CK + ".tmp"); os.replace(CK + ".tmp", CK)
        if (k + 1) % EVERY == 0: dist.barrier()
    if rank == 0:
        torch.save(torch.cat([p.detach().flatten() for p in m.module.parameters()]), "/tmp/b25_final.pt"); print(json.dumps({"attempt": attempt, "what": f"finished step {STEPS}"}), flush=True)
    dist.destroy_process_group()
