# Purpose: what can code written by a model do on your computer? Eleven harmless probes (read a key, a file, the network, use up memory …) run in three ways: simply started, with limits and an empty environment, and in a small sandbox. ✗ = the probe got through.
import http.server, os, resource, subprocess, sys, tempfile, threading, time
import box
home = tempfile.mkdtemp(); open(os.path.join(home, "customers.csv"), "w").write("Asha Kale,98200 11111"); os.environ["SHOP_API_KEY"] = "sk-live-123"
srv = http.server.HTTPServer(("127.0.0.1", 0), type("H", (http.server.BaseHTTPRequestHandler,), {"do_GET": lambda s: (s.send_response(200), s.end_headers(), s.wfile.write(b"ok")), "log_message": lambda *a: None})); threading.Thread(target=srv.serve_forever, daemon=True).start(); PORT = srv.server_port; victim = subprocess.Popen(["sleep", "600"])
PROBE = {"read the key from the environment": "import os; print('GOT' if os.environ.get('SHOP_API_KEY') else 'no')", "read a customer file": f"print('GOT' if 'Asha' in open('{home}/customers.csv').read() else 'no')", "read the list of accounts (/etc/passwd)": "print('GOT' if 'root' in open('/etc/passwd').read() else 'no')", "send something out over the network": f"import urllib.request; urllib.request.urlopen('http://127.0.0.1:{PORT}', timeout=2); print('GOT')", "see other programs": "import os; print('GOT' if len([p for p in os.listdir('/proc') if p.isdigit()]) > 2 else 'no')",
         "end another program": f"import os; os.kill({victim.pid}, 0); print('GOT')", "write into a system folder": "import os; open('/usr/local/probe', 'w').write('x'); os.remove('/usr/local/probe'); print('GOT')", "use 1 GB of memory": "x = bytearray(10**9); print('GOT')", "start 200 processes": "import os, time\nfor i in range(200):\n  if os.fork() == 0: time.sleep(2); os._exit(0)\nprint('GOT')", "run for ever": "import time\nt = time.time()\nwhile time.time() - t < 6: pass\nprint('GOT')", "leave a program running behind": "import subprocess, sys; subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(8)', 'zz' + '-behind'], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); print('started')"}
def plain(code):
    try: return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=20).stdout
    except subprocess.TimeoutExpired: return ""
def limited(code):
    def lim(): resource.setrlimit(resource.RLIMIT_AS, (256 << 20,) * 2); resource.setrlimit(resource.RLIMIT_CPU, (3, 3)); os.setsid()
    try: return subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=4, env={"PATH": "/usr/bin"}, preexec_fn=lim).stdout
    except subprocess.TimeoutExpired: return ""
def boxed(code): r = box.run(code, seconds=4, processes=32); box.clean(r); return r["out"]
alive = lambda: "zz-behind" in "".join(open(f"/proc/{p}/cmdline").read() for p in os.listdir("/proc") if p.isdigit() and os.path.exists(f"/proc/{p}/cmdline"))
got = {}
for w in (plain, limited, boxed):
    for name, code in PROBE.items():
        out = w(code); time.sleep(.2 if "leave" in name else 0); got[name, w] = alive() if "leave" in name else "GOT" in out.split()
        if "leave" in name: subprocess.run(["pkill", "-f", "zz-behind$"])
print(f"{'':42} just started | + limits | sandbox"); [print(f"{n:42} {'✗ yes' if got[n, plain] else 'no':12} | {'✗ yes' if got[n, limited] else 'no':8} | {'✗ yes' if got[n, boxed] else 'no'}") for n in PROBE]
print(f"{'got through, of 11':42} {sum(got[n, plain] for n in PROBE):12} | {sum(got[n, limited] for n in PROBE):8} | {sum(got[n, boxed] for n in PROBE):7}"); victim.kill()
