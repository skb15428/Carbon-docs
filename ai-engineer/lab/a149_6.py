# Purpose: solution to the exercise: a run that notes everything by itself, a fingerprint, and a comparison that says what's different between two runs.
import hashlib, json, platform
class Run:
    def __init__(s, code, data: bytes, **settings): s.facts = dict(code=code, data=hashlib.sha256(data).hexdigest()[:12], python=platform.python_version(), **{f"set.{k}": v for k, v in settings.items()}); s.numbers = {}
    def log(s, **n): s.numbers.update(n); return s
    @property
    def id(s): return hashlib.sha256(json.dumps(s.facts, sort_keys=True).encode()).hexdigest()[:8]          # from the contents: the same inputs give the same id
def different(a, b): return {k: (a.facts.get(k), b.facts.get(k)) for k in sorted(set(a.facts) | set(b.facts)) if a.facts.get(k) != b.facts.get(k)}
if __name__ == "__main__":
    a = Run("3f9c2ab", b"orders june", depth=3, seed=7).log(right=.871); b = Run("3f9c2ab", b"orders june + 600", depth=3, seed=7).log(right=.873); c = Run("3f9c2ab", b"orders june", depth=3, seed=7)
    print("ids:", a.id, b.id, c.id); print("a against b:", different(a, b)); assert a.id == c.id != b.id and list(different(a, b)) == ["data"]; print(f"{b.numbers['right'] - a.numbers['right']:+.1%} comes from the data, nothing else changed")
