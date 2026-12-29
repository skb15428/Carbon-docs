# Purpose: several workers, one model. Each calculates its part of the examples, then they pass their gradients round in a ring until all have the average. We build the ring by hand, count what goes over the line, and check with real processes that the result's the same as with one large worker.
import os, tempfile, time, numpy as np, torch, torch.distributed as dist, torch.multiprocessing as mp, torch.nn.functional as F
from tune import CTX, Net, corpus
def ring(G):          # G: one long list of numbers per worker; returns the sums and what each one has sent
    N = len(G); P = [np.array_split(g.copy(), N) for g in G]; sent = 0
    for s in range(N - 1):          # round 1: each passes one piece on, the neighbour adds it up
        out = [P[w][(w - s) % N].copy() for w in range(N)]; [P[(w + 1) % N].__setitem__((w - s) % N, P[(w + 1) % N][(w - s) % N] + out[w]) for w in range(N)]; sent += len(out[0])
    for s in range(N - 1):          # round 2: the finished sums go round
        out = [P[w][(w + 1 - s) % N].copy() for w in range(N)]; [P[(w + 1) % N].__setitem__((w + 1 - s) % N, out[w]) for w in range(N)]; sent += len(out[0])
    return [np.concatenate(p) for p in P], sent
def group(n=16): x = corpus()[1]; return torch.stack([x[i * 200:i * 200 + CTX + 1] for i in range(n)])
def grads(m, b): F.cross_entropy(m(b[:, :-1]).flatten(0, 1), b[:, 1:].flatten()).backward(); return torch.cat([p.grad.flatten() for p in m.parameters()])
def worker(rank, N, port, out):
    os.environ.update(GLOO_SOCKET_IFNAME="lo", TORCH_CPP_LOG_LEVEL="ERROR", MASTER_ADDR="127.0.0.1", MASTER_PORT=str(port)); torch.set_num_threads(1); dist.init_process_group("gloo", rank=rank, world_size=N); m = Net(); g = grads(m, group()[rank::N]); t = time.time(); dist.all_reduce(g); g /= N; t = time.time() - t
    if rank == 0: torch.save((g, t), out)
    dist.barrier(); dist.destroy_process_group()
if __name__ == "__main__":
    r = np.random.default_rng(0); print("workers | sent by each, in sizes of the model | over one central worker (it sends and receives)")
    for N in (2, 4, 8, 64): G = [r.normal(size=6400) for _ in range(N)]; R, s = ring(G); assert all(np.allclose(x, sum(G)) for x in R); print(f"{N:7} | {s / 6400:34.2f} | {2 * (N - 1)}")
    one = grads(Net(), group()).numpy(); os.environ["TORCH_CPP_LOG_LEVEL"] = "ERROR"; out = tempfile.mktemp(); mp.spawn(worker, (2, 29533, out), nprocs=2); two, t = torch.load(out); two = two.numpy(); os.remove(out)
    print(f"\n16 examples in one process, or 8 + 8 in two real ones: largest difference between the gradients {np.abs(one - two).max():.1e} (largest gradient {np.abs(one).max():.2f}); passing round {len(one) * 4 / 1e6:.1f} MB took {t * 1000:.0f} ms")
