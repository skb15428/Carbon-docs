# Purpose: what an orchestrator (Airflow, Dagster, Prefect) really does, in 25 lines: knows what depends on what, starts what's ready, tries again, and after a repair only runs what's still missing. At 03:12 the exchange-rate service is down.
import collections
class Flow:
    def __init__(s): s.steps, s.done, s.log = {}, set(), []
    def step(s, *needs, tries=1): return lambda f: s.steps.setdefault(f.__name__, (f, needs, tries)) and f
    def run(s):
        for name in s.order():
            f, needs, tries = s.steps[name]
            if name in s.done: s.log.append((name, "already there")); continue
            if any(n not in s.done for n in needs): s.log.append((name, "waits for " + ", ".join(n for n in needs if n not in s.done))); continue
            for k in range(1, tries + 1):
                try: f(); s.done.add(name); s.log.append((name, "ok" + (f" at attempt {k}" if k > 1 else ""))); break
                except Exception as e: s.log.append((name, f"✗ {e}" + (", trying again" if k < tries else ", gives up")))
        return len(s.done) == len(s.steps)
    def order(s):          # nobody before the ones it needs
        left, out = dict(s.steps), []
        while left: ready = [n for n, (_, needs, _) in left.items() if all(x in out for x in needs)]; assert ready, "a circle: " + ", ".join(left); out += ready; [left.pop(n) for n in ready]
        return out
if __name__ == "__main__":
    F, world = Flow(), {"rates": 99}; hit = collections.Counter()
    @F.step()
    def orders(): hit["orders"] += 1
    @F.step(tries=3)
    def rates():
        world["rates"] -= 1
        if world["rates"] > 0: raise IOError("rate service: 503")
    @F.step("orders", "rates")
    def features(): pass
    @F.step("orders")
    def report(): pass
    @F.step("features")
    def train(): pass
    print("order:", " → ".join(F.order()), "\n\n03:10, first run"); F.run(); [print(f"   {n:9} {t}") for n, t in F.log]; world["rates"] = 0; F.log.clear(); print("\n08:30, the service is back: same command again"); print("   all done:", F.run()); [print(f"   {n:9} {t}") for n, t in F.log]; print(f"\norders were loaded {hit['orders']} time. The report wasn't held up, for it doesn't need the rates")
