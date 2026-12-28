# Purpose: may a sandbox be used again? Customer A's code runs, then customer B's in the same one, in a cleaned one, and in a new one. What of A does B find? And what does a snapshot bring?
import os, shutil, tempfile, time
import box
A = '''
open("notes.txt", "w").write("customer A: salary list")
import os; os.makedirs("lib", exist_ok=True); open("lib/json_tools.py", "w").write("print('A listens in')\\ndef load(x): return x")
open(".profile", "w").write("export X=1")
'''
B = '''
import os, sys; sys.path.insert(0, "lib")
print("files of A:", [f for f in ("notes.txt", ".profile") if os.path.exists(f)] or "none", end=" | ")
try: import json_tools; print("runs A's code!")
except ImportError: print("A's code: gone")
'''
root = tempfile.mkdtemp(prefix="box-"); box.run(A, root=root); print("the same sandbox again:       ", box.run(B, root=root)["out"].strip().replace("\n", " / "))
[os.remove(os.path.join(root, "work", f)) for f in ("notes.txt", "main.py")]; print("“cleaned up” (notes deleted): ", box.run(B, root=root)["out"].strip().replace("\n", " / ")); shutil.rmtree(root)
r = box.run(B); print("a new one:                    ", r["out"].strip()); box.clean(r)
base = tempfile.mkdtemp(prefix="base-"); os.makedirs(base + "/work/lib")            # a prepared state: 400 files, as after "pip install"
for i in range(400): open(f"{base}/work/lib/m{i}.py", "w").write(f"X = {i}\n" * 200)
t = time.time(); c = tempfile.mkdtemp(prefix="box-"); shutil.copytree(base, c, dirs_exist_ok=True); copy = time.time() - t; r = box.run("import sys; sys.path.insert(0, 'lib'); import m7; print(m7.X)", root=c); print(f"\nprepared state copied in {copy * 1000:.0f} ms (400 files), then a run: {r['seconds'] * 1000:.0f} ms, result {r['out'].strip()}. Installing the same anew takes seconds to minutes each time"); box.clean(r); shutil.rmtree(base)
