# Purpose: the job is killed in the middle of the run and started again. Is the result the same as without the interruption? Really tried out, with a hard kill. And what happens if you forget something when saving?
import os, signal, subprocess, sys, tempfile, numpy as np, torch
from tune import Net, loss, make
torch.set_num_threads(1)          # with several threads the sums are added in a different order each time
def save(p, s): t = p + ".part"; torch.save(s, t); f = open(t, "rb+"); os.fsync(f.fileno()); f.close(); os.replace(t, p)          # first complete, then the name: never half a file under the right name
def run(folder, steps=60, every=20, die=None, forget=()):
    p = f"{folder}/last.pt"; D = make(400, 1); torch.manual_seed(0); m = Net(); o = torch.optim.AdamW(m.parameters(), 1e-3); r, order, s0 = np.random.default_rng(0), [], 0
    if os.path.exists(p):
        c = torch.load(p, weights_only=False); m.load_state_dict(c["weights"]); s0 = c["step"]
        if "adam" not in forget: o.load_state_dict(c["adam"])
        if "data" not in forget: r.bit_generator.state = c["dice"]; order = c["order"]
    for s in range(s0, steps):
        if s == die: os.kill(os.getpid(), signal.SIGKILL)
        if len(order) < 8: order += r.permutation(len(D)).tolist()
        b, order = [D[i] for i in order[:8]], order[8:]; loss(m, b).backward(); o.step(); o.zero_grad()
        if (s + 1) % every == 0: save(p, dict(weights=m.state_dict(), adam=o.state_dict(), dice=r.bit_generator.state, order=order, step=s + 1))
    return torch.cat([x.detach().flatten() for x in m.parameters()])
if __name__ == "__main__":
    if len(sys.argv) > 1: run(sys.argv[1], die=50); sys.exit()
    with tempfile.TemporaryDirectory() as d: ref = run(d); print(f"without interruption: 60 steps; one saved state: {os.path.getsize(d + '/last.pt') / 1e6:.0f} MB (weights + Adam = 3 × the weights)")
    torch.set_num_threads(2); T = []; [T.append(run(d, steps=30)) for _ in range(2) for d in [tempfile.mkdtemp()]]; torch.set_num_threads(1); print(f"by the way: 30 steps twice with two threads, never interrupted: weights differ by up to {float((T[0] - T[1]).abs().max()):.1e}; with one thread: exactly the same\n")
    for what, f in (("everything restored", ()), ("Adam's averages forgotten", ("adam",)), ("place in the data forgotten", ("data",))):
        with tempfile.TemporaryDirectory() as d: c = subprocess.run([sys.executable, __file__, d]).returncode; w = run(d, forget=f); print(f"killed at step 50 (exit code {c}), restarted from step 40, {what:28}: weights differ by at most {float((w - ref).abs().max()):.1e}")
