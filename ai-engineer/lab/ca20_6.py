# Purpose: “Show code” is the most-used button of a playground. The prompt has quotation marks in it, a line break, curly brackets, a backslash. Does the code still run? 1,000 random prompts, two generators, and the code's really run: does exactly the same question arrive?
import json, random, warnings
warnings.simplefilter("ignore")
def state(r): bits = ["Say \"hello\"", "it's", "{name}", "C:\\new\\table", "line one\nline two", "₹500 और चाय", "'''", '"""', "100%", "${x}", "end\\", "# no comment", "\t tab", "plain words"]; return dict(model="fast", settings={"temperature": .7, "stop": ["END"]} if r.random() < .5 else {}, messages=[{"role": "system", "content": " ".join(r.sample(bits, r.randrange(1, 4)))}, {"role": "user", "content": " ".join(r.sample(bits, r.randrange(1, 5)))}])
def naive(s): m = ",\n    ".join('{"role": "%s", "content": "%s"}' % (x["role"], x["content"]) for x in s["messages"]); k = "".join(f", {a}={b}" for a, b in s["settings"].items()); return f'client.chat(model="{s["model"]}", messages=[\n    {m}]{k})'
def careful(s): m = ",\n    ".join("{" + ", ".join(f"{json.dumps(k)}: {literal(v)}" for k, v in x.items()) + "}" for x in s["messages"]); k = "".join(f", {a}={literal(b)}" for a, b in s["settings"].items()); return f"client.chat(model={literal(s['model'])}, messages=[\n    {m}]{k})"
def literal(v): return repr(v)          # Python writes its own values so that Python can read them; for JavaScript that's json.dumps
class Client:          # stand-in: notes what arrives
    def chat(s, **k): s.got = k
def same(code, s):
    c = Client()
    try: exec(code, {"client": c})
    except Exception as e: return type(e).__name__
    return "same" if c.got == dict(model=s["model"], messages=s["messages"], **s["settings"]) else "runs, but asks something else"
if __name__ == "__main__":
    r = random.Random(0); S = [state(r) for _ in range(1000)]
    for n, f in (("put between quotation marks", naive), ("written by the language itself", careful)):
        K = {}; [K.__setitem__(x, K.get(x, 0) + 1) for x in (same(f(s), s) for s in S)]; print(f"{n:31}: " + ", ".join(f"{k} {v / 10:.1f}%" for k, v in sorted(K.items(), key=lambda x: -x[1])))
    s = dict(model="fast", settings={"temperature": .7}, messages=[{"role": "user", "content": "Read C:\\new\\table and say \"done\"."}]); print("\nprompt:", s["messages"][0]["content"], "\n\n" + careful(s)); evil = dict(model="fast", settings={}, messages=[{"role": "user", "content": 'hi"}]); print("I am code from the prompt"); client.chat(model="x", messages=[{"role": "user", "content": "'}]); print("\nand a prompt that wants to become code:"); print("   naive  → ", end=""); same(naive(evil), evil); print("   careful →", same(careful(evil), evil))
