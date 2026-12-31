# Purpose: an image pipeline driven by an instruction file: the file lists steps (resize, crop, rotate, grayscale, blur); every step is checked before any image is touched; each image is processed on its own so one broken file doesn’t stop the batch; outputs are written safely and skipped on a re-run unless the image or the instructions changed.
import hashlib, json, os, shutil, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFilter
STEPS = {                                                                      # op → {parameter: (type, lowest, highest)}
    "resize": {"width": (int, 1, 8000)}, "crop": {"box": (list, None, None)}, "rotate": {"degrees": (int, -360, 360)},
    "grayscale": {}, "blur": {"radius": (float, 0, 50)}}
def check(instr):
    errors = []
    if not isinstance(instr.get("steps"), list) or not instr["steps"]: return ["“steps” must be a non-empty list"]
    if instr.get("format", "png") not in ("png", "jpeg", "webp"): errors.append(f"format {instr.get('format')!r} not supported")
    for i, st in enumerate(instr["steps"], 1):
        op = st.get("op")
        if op not in STEPS: errors.append(f"step {i}: unknown op {op!r} (known: {', '.join(STEPS)})"); continue
        for name, (typ, lo, hi) in STEPS[op].items():
            if name not in st: errors.append(f"step {i} ({op}): missing “{name}”"); continue
            v = st[name]
            if typ is float and isinstance(v, int): v = float(v)
            if not isinstance(v, typ) or isinstance(v, bool): errors.append(f"step {i} ({op}): “{name}” must be {typ.__name__}, got {v!r}"); continue
            if lo is not None and not lo <= v <= hi: errors.append(f"step {i} ({op}): “{name}” = {v} outside {lo}–{hi}")
            if op == "crop" and not (len(v) == 4 and all(isinstance(x, int) for x in v) and v[0] < v[2] and v[1] < v[3]): errors.append(f"step {i} (crop): box must be [left, top, right, bottom]")
        for extra in set(st) - set(STEPS[op]) - {"op"}: errors.append(f"step {i} ({op}): unknown parameter “{extra}”")
    return errors
def apply(im, st):
    if st["op"] == "resize": w = st["width"]; return im.resize((w, max(1, round(im.height * w / im.width))))
    if st["op"] == "crop":
        l, t, r, b = st["box"]
        if r > im.width or b > im.height: raise ValueError(f"crop box {st['box']} outside the {im.width}×{im.height} image")   # PIL would pad with black
        return im.crop((l, t, r, b))
    if st["op"] == "rotate": return im.rotate(st["degrees"], expand=True)
    if st["op"] == "grayscale": return im.convert("L")
    if st["op"] == "blur": return im.filter(ImageFilter.GaussianBlur(st["radius"]))
def one(job):
    src, out_dir, instr, key = job
    try:
        with Image.open(src) as im: im.load(); im = im.convert("RGB")
        for st in instr["steps"]: im = apply(im, st)
        dst = os.path.join(out_dir, os.path.splitext(os.path.basename(src))[0] + "." + instr.get("format", "png"))
        im.save(dst + ".tmp", format=instr.get("format", "png").upper()); os.replace(dst + ".tmp", dst)   # never a half-written output
        return {"src": os.path.basename(src), "status": "done", "key": key, "size": im.size}
    except Exception as e: return {"src": os.path.basename(src), "status": "failed", "error": f"{type(e).__name__}: {str(e).replace(src, os.path.basename(src))[:70]}"}
def run(in_dir, out_dir, instr_file, workers=2):
    instr = json.load(open(instr_file)); errors = check(instr)
    if errors: return {"refused": errors}
    os.makedirs(out_dir, exist_ok=True); mpath = os.path.join(out_dir, "manifest.json")
    manifest = json.load(open(mpath)) if os.path.exists(mpath) else {}; rules = json.dumps(instr, sort_keys=True).encode()
    jobs, skipped = [], 0
    for name in sorted(os.listdir(in_dir)):
        src = os.path.join(in_dir, name); key = hashlib.sha256(open(src, "rb").read() + rules).hexdigest()[:16]   # same image + same rules = same output
        if manifest.get(name, {}).get("key") == key and manifest[name]["status"] == "done": skipped += 1; continue
        jobs.append((src, out_dir, instr, key))
    with ProcessPoolExecutor(workers) as pool: results = list(pool.map(one, jobs))
    for r in results: manifest[r["src"]] = r
    json.dump(manifest, open(mpath + ".tmp", "w"), indent=1); os.replace(mpath + ".tmp", mpath)
    return {"done": sum(r["status"] == "done" for r in results), "failed": [r for r in results if r["status"] == "failed"], "skipped": skipped}

if __name__ == "__main__":
    work = tempfile.mkdtemp(prefix="b26img_"); inp = f"{work}/in"; os.makedirs(inp)
    for i in range(40):                                                         # 40 product photos, 3000 × 2000
        im = Image.new("RGB", (3000, 2000), (40 + i * 5, 90, 160)); d = ImageDraw.Draw(im); d.rectangle((500 + i * 10, 300, 2200, 1600), fill=(230, 200, 120)); im.save(f"{inp}/sofa{i:02}.jpg", quality=90)
    open(f"{inp}/sofa40.jpg", "wb").write(b"not really a jpeg"); open(f"{inp}/sofa41.jpg", "wb").write(open(f"{inp}/sofa01.jpg", "rb").read()[:5000])
    bad = {"steps": [{"op": "resize", "width": "256"}, {"op": "sharpen"}, {"op": "crop", "box": [0, 0, 100]}, {"op": "rotate", "degrees": 90, "fill": "white"}, {"op": "blur"}], "format": "gif"}
    json.dump(bad, open(f"{work}/bad.json", "w"))
    print("instruction file with mistakes:"); [print("  " + e) for e in run(inp, f"{work}/out", f"{work}/bad.json")["refused"]]
    good = {"steps": [{"op": "resize", "width": 600}, {"op": "crop", "box": [50, 0, 550, 400]}, {"op": "grayscale"}, {"op": "blur", "radius": 1.5}], "format": "png"}
    json.dump(good, open(f"{work}/good.json", "w"))
    for label, workers in (("first run, 1 process ", 1), ("first run, 2 processes", 2)):
        if os.path.exists(f"{work}/out"): shutil.rmtree(f"{work}/out")
        t0 = time.perf_counter(); r = run(inp, f"{work}/out", f"{work}/good.json", workers); t = time.perf_counter() - t0
        print(f"\n{label}: {r['done']} done, {len(r['failed'])} failed, {r['skipped']} skipped in {t:.2f} s")
    for f in r["failed"]: print(f"  {f['src']}: {f['error']}")
    t0 = time.perf_counter(); r = run(inp, f"{work}/out", f"{work}/good.json"); print(f"run again, nothing changed: {r['done']} done, {len(r['failed'])} failed again, {r['skipped']} skipped in {time.perf_counter() - t0:.2f} s")
    Image.new("RGB", (3000, 2000), "white").save(f"{inp}/sofa07.jpg"); r = run(inp, f"{work}/out", f"{work}/good.json")
    print(f"one photo replaced: {r['done']} done, {len(r['failed'])} failed again, {r['skipped']} skipped")
    good["steps"][0]["width"] = 400; json.dump(good, open(f"{work}/good.json", "w")); r = run(inp, f"{work}/out", f"{work}/good.json")
    print(f"instructions changed (width 400): {r['done']} done, {len(r['failed'])} failed, {r['skipped']} skipped")
    print(f"  {r['failed'][0]['src']}: {r['failed'][0]['error']}")
    print(f"the outputs of the last good run are still there: {Image.open(f'{work}/out/sofa03.png').size}, mode {Image.open(f'{work}/out/sofa03.png').mode}; no .tmp files left: {not any(n.endswith('.tmp') for n in os.listdir(f'{work}/out'))}")
    shutil.rmtree(work)
