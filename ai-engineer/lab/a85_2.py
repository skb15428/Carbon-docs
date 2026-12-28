# Purpose: what does safety cost at start-up? Measures how long it takes until "print(1)" has run: in the same program, as a process, in the small sandbox, in WebAssembly, and with sandboxes that are kept ready. Then: what does that mean for an agent with 40 code steps?
import queue, statistics as st, subprocess, sys, threading, time
import box
def ms(f, n=20): f(); T = []; [T.append((lambda t: (f(), time.perf_counter() - t)[1])(time.perf_counter())) for _ in range(n)]; return st.median(T) * 1000, sorted(T)[int(n * .95) - 1] * 1000
def sandbox(): box.clean(box.run("print(1)"))
import wasmtime                                                               # pip install wasmtime
eng = wasmtime.Engine(); mod = wasmtime.Module(eng, "(module (memory 1) (func (export \"f\") (result i32) i32.const 1))")
def wasm(): s = wasmtime.Store(eng); wasmtime.Instance(s, mod, []).exports(s)["f"](s)
class Ready:                                                                  # keeps n started interpreters that only wait for code; each is used once and replaced in the background
    def __init__(self, n=4): self.q = queue.Queue(); [self.add() for _ in range(n)]
    def add(self): p = subprocess.Popen([sys.executable, "-I", "-c", "import sys; print('ready', flush=True); exec(sys.stdin.read())"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True); p.stdout.readline(); self.q.put(p)
    def run(self, code): p = self.q.get(); out = p.communicate(code)[0]; threading.Thread(target=self.add).start(); return out
pool = Ready(); R = {"exec() in your own program (no protection!)": ms(lambda: exec("x = 1")), "WebAssembly, a tiny module": ms(wasm), "a new process": ms(lambda: subprocess.run([sys.executable, "-I", "-c", "print(1)"], capture_output=True)), "our small sandbox": ms(sandbox), "kept ready (4 processes waiting)": ms(lambda: (pool.run("print(1)"), time.sleep(.1)))}
a, b = R["kept ready (4 processes waiting)"]; R["kept ready (4 processes waiting)"] = (a - 100.1, b - 100.1)
print(f"{'until print(1) has run':46} median | 95% under"); [print(f"{k:46} {a:7.2f} ms | {b:7.2f} ms") for k, (a, b) in R.items()]
print("\nan agent with 40 code steps waits for starting:"); [print(f"  {n:44} {40 * t / 1000:6.1f} s") for n, t in (("our sandbox, new each time", R["our small sandbox"][0]), ("a cloud sandbox, new each time (≈ 700 ms)", 700), ("a cloud sandbox, one for the whole task", 700 / 40))]
