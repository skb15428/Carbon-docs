# Purpose: reading the display board of a server. vLLM shows its numbers under /metrics. Here they're read in, the slowest 5% worked out from the counters of the time classes, and translated into a diagnosis: what's the problem, what do you do?
import re
def read(text):
    M = {}
    for l in text.strip().split("\n"):
        if m := re.match(r'vllm:(\w+?)(?:\{(.*?)\})? ([\d.e+]+)$', l.strip()): le = re.search(r'le="([\d.+Inf]+)"', m[2] or ""); (M.setdefault(m[1], []).append((float(le[1].replace("+Inf", "inf")), float(m[3]))) if le else M.__setitem__(m[1], float(m[3])))
    return M
def quantile(buckets, q):          # counters “at most x seconds”: find the class in which the q-th person lies, and go into it in proportion
    B = sorted(buckets); want, a, n0 = q * B[-1][1], 0., 0.
    for x, n in B:
        if n >= want: return a if x == float("inf") else a + (x - a) * (want - n0) / max(n - n0, 1e-9)
        a, n0 = x, n
def doctor(M):
    f, g, run, wait, kv, out, hit = quantile(M["time_to_first_token_seconds_bucket"], .95), quantile(M["inter_token_latency_seconds_bucket"], .95), M["num_requests_running"], M["num_requests_waiting"], M["kv_cache_usage_perc"], M["num_preemptions_total"], M["prefix_cache_hits_total"] / max(1, M["prefix_cache_queries_total"]); d = []
    if wait > .1 * run and kv > .9: d.append("room for notes is full → fewer/shorter requests, notes in 8 bits, more servers")
    elif wait > .1 * run and kv < .6: d.append("queue although there’s room → raise max_num_seqs")
    if out > 20: d.append("people are being put out → max_num_seqs down or more room")
    if g > .15 and wait <= .1 * run: d.append("long questions stop the others → fewer tokens per round, or a lane of their own")
    if hit < .1: d.append("hardly any known beginnings → check the order in the prompt (topic 108)")
    return dict(first95=round(f, 2), gap95=round(g * 1000), running=int(run), waiting=int(wait), notes=f"{kv:.0%}", known=f"{hit:.0%}"), d or ["all right"]
def board(run, wait, kv, out, hits, first, gap):          # makes such a page for practising; first, gap: people per time class
    b = lambda n, cls: "\n".join(f'vllm:{n}_bucket{{le="{x}",model_name="m"}} {c}' for x, c in cls); return f"# TYPE vllm:num_requests_running gauge\nvllm:num_requests_running{{model_name=\"m\"}} {run}\nvllm:num_requests_waiting{{model_name=\"m\"}} {wait}\nvllm:kv_cache_usage_perc{{model_name=\"m\"}} {kv}\nvllm:num_preemptions_total{{model_name=\"m\"}} {out}\nvllm:prefix_cache_queries_total{{model_name=\"m\"}} 100000\nvllm:prefix_cache_hits_total{{model_name=\"m\"}} {hits}\n" + b("time_to_first_token_seconds", first) + "\n" + b("inter_token_latency_seconds", gap)
CASES = {"Monday": board(38, 1, .55, 0, 62000, [(.1, 300), (.25, 700), (.5, 960), (1., 990), ("+Inf", 1000)], [(.025, 40000), (.05, 97000), (.1, 99500), ("+Inf", 100000)]), "Tuesday": board(52, 40, .98, 180, 60000, [(.5, 100), (1., 300), (5., 800), (10., 980), ("+Inf", 1000)], [(.05, 80000), (.1, 97000), ("+Inf", 100000)]), "Wednesday": board(16, 55, .22, 0, 61000, [(.5, 100), (5., 500), (20., 990), ("+Inf", 1000)], [(.025, 95000), (.05, 99000), ("+Inf", 100000)]), "Thursday": board(35, 2, .6, 0, 2000, [(.25, 600), (.5, 960), (1., 990), ("+Inf", 1000)], [(.05, 90000), (.1, 92000), (.5, 97000), (1., 99900), ("+Inf", 100000)])}
if __name__ == "__main__":
    print("\n".join(CASES["Monday"].split("\n")[1:5]) + "\n…\n")
    for n, t in CASES.items(): a, d = doctor(read(t)); print(f"{n:9} {a}\n          → " + "\n          → ".join(d))
