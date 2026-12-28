# Purpose: limits, tried out. Six programs that go wrong in different ways, as models write them every day. What does the agent get back, and how long did it take? Without limits the first one would run for ever.
import box
CASES = {"endless loop": "while True: pass", "waits for input": "name = input('Your name? ')\nprint(name)", "too much memory": "rows = [list(range(1000)) for _ in range(10**7)]", "prints without end": "while True: print('found nothing, trying again')", "fills the disk": "f = open('big.bin', 'wb')\nfor _ in range(1000): f.write(b'x' * 10**6)", "start, start, start": "import os, time\nfor i in range(1000):\n    if os.fork() == 0: time.sleep(9); os._exit(0)", "all right": "print(sum(range(10)))"}
print(f"{'program':22} seconds | ended by | what the agent gets to read")
for name, code in CASES.items():
    r = box.run(code, seconds=2, memory_mb=128, processes=20, out_max=300); lines = [l for l in r["out"].strip().split("\n") if l.strip()]; last = lines[-1] if lines else ""
    print(f"{name:22} {r['seconds']:7.2f} | {r['end']:19} | {last[:70]!r}{f' ({len(lines)} lines)' if len(lines) > 9 else ''}"); box.clean(r)
