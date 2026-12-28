# Purpose: messy work belongs into a helper. Five questions about real source code (Python's own library): how much text does the main agent swallow if it searches itself, and how much if a helper searches and returns two lines? Real searches, real files, real token counts.
import os, re, sysconfig, tiktoken
enc = tiktoken.get_encoding("o200k_base"); n = lambda t: len(enc.encode(t, disallowed_special=())); LIB = sysconfig.get_paths()["stdlib"]
FILES = [os.path.join(d, f) for d, ds, fs in os.walk(LIB) if not re.search(r"site-packages|dist-packages|/test|idlelib|__pycache__|config-|ensurepip", d) for f in fs if f.endswith(".py")]
def grep(p, most=250): out = [f"{os.path.relpath(f, LIB)}:{i}: {l.rstrip()[:160]}" for f in FILES for i, l in enumerate(open(f, encoding="utf8", errors="ignore"), 1) if re.search(p, l)]; return "\n".join(out[:most])
def read(name, a=1, b=2000): return "".join(open(os.path.join(LIB, name), encoding="utf8").readlines()[a - 1:b])
Q = [("Where does asyncio cancel a task when the time is up?", [("grep", "timeout"), ("grep", r"\.cancel\("), ("read", "asyncio/tasks.py"), ("read", "asyncio/timeouts.py")], "asyncio/timeouts.py, Timeout._on_timeout(): calls self._task.cancel(); __aexit__ turns it into TimeoutError."),
     ("How does json write a date?", [("grep", "def default"), ("read", "json/encoder.py")], "Not at all: json/encoder.py, JSONEncoder.default() raises TypeError; override it or pass default=str."),
     ("What's the default size of the lru_cache?", [("grep", "maxsize"), ("read", "functools.py")], "functools.py, lru_cache(maxsize=128, typed=False)."),
     ("Which errors does shutil.copy2 swallow?", [("grep", "copystat"), ("read", "shutil.py")], "shutil.py, copystat(): file systems that don't support attributes (ENOTSUP, EOPNOTSUPP, ENODATA) are ignored."),
     ("Where are HTTP headers checked for line breaks?", [("grep", r"\\r|\\n.*header|header.*\\n"), ("read", "http/client.py")], "http/client.py, putheader() with _is_illegal_header_value: raises ValueError.")]
print(f"{len(FILES)} files\n{'question':52} read by itself | with a helper"); own = tot = 0
for q, steps, answer in Q: t = sum(n(grep(a) if k == "grep" else read(a)) for k, a in steps); h = n(q) + n(answer) + 60; own += t; tot += h; print(f"{q:52} {t:10,}     | {h:8}")
print(f"{'together, in the main agent’s context':52} {own:10,}     | {tot:8}"); print(f"after these five questions a window of 200,000 is {own / 2000:.0f}% full, or {tot / 2000:.1f}%. The helper reads the same amount, but its context is thrown away afterwards")
