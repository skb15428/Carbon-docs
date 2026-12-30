# Purpose: solution to the exercise: an as-of join by hand, in one pass through both sorted lists, and a test that catches a value from the future.
def as_of(events, values, late=0):          # events: (key, time), values: (key, time, value); late: hours until a value is really available
    V = sorted((t + late, k, v) for k, t, v in values); now, out, i = {}, {}, 0
    for t, k, n in sorted((t, k, n) for n, (k, t) in enumerate(events)):
        while i < len(V) and V[i][0] < t: now[V[i][1]] = V[i][2]; i += 1
        out[n] = now.get(k)
    return [out[n] for n in range(len(events))]
def leaks(joined, events, values): return [n for n, (k, t) in enumerate(events) if joined[n] is not None and not any(kk == k and tt < t and v == joined[n] for kk, tt, v in values)]          # values that didn't exist yet
if __name__ == "__main__":
    E = [("asha", 10), ("asha", 30), ("ravi", 12), ("ravi", 5)]; V = [("asha", 8, 1), ("asha", 30, 2), ("asha", 40, 3), ("ravi", 11, 7)]
    J = as_of(E, V); print("as of the time:      ", J); latest = [{"asha": 3, "ravi": 7}[k] for k, _ in E]; print("simply the latest:   ", latest, "→ from the future at", leaks(latest, E, V)); print("values 3 hours late: ", as_of(E, V, 3)); assert J == [1, 1, 7, None] and leaks(J, E, V) == [] and as_of(E, V, 3) == [None, 1, None, None]
