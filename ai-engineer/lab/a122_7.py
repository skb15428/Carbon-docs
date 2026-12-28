# Purpose: two tools as an exercise. explain(): why has the bill changed, taken apart into number, length, mix of models and price, so that the parts add up exactly. Guard: an agent's purse, that sees a loop coming and stops in time.
def explain(a, b):          # a, b: {model: (questions, tokens in, tokens out per question, price in, price out)}; change one thing after the other and note what it does to the sum
    total = lambda N, S, I, O, P: sum(N * S[m] * (I[m] * P[m][0] + O[m] * P[m][1]) / 1e6 for m in S); M = sorted(set(a) | set(b)); z = (0, 0, 0, (0, 0))
    def parts(x): n = sum(v[0] for v in x.values()); g = lambda m, k, y: (x.get(m) or y[m])[k]; return n, {m: x[m][0] / n if m in x else 0. for m in M}, x
    (na, sa, _), (nb, sb, _) = parts(a), parts(b); pick = lambda x, y, k: {m: (x.get(m) or y[m])[k] for m in M}; ia, ib, oa, ob = pick(a, b, 1), pick(b, a, 1), pick(a, b, 2), pick(b, a, 2); pa, pb = {m: (a.get(m) or b[m])[3:] for m in M}, {m: (b.get(m) or a[m])[3:] for m in M}
    steps = [("number of questions", (nb, sa, ia, oa, pa)), ("mix of models", (nb, sb, ia, oa, pa)), ("length of the questions", (nb, sb, ib, oa, pa)), ("length of the answers", (nb, sb, ib, ob, pa)), ("prices", (nb, sb, ib, ob, pb))]; last = start = total(na, sa, ia, oa, pa); out = []
    for n, s in steps: x = total(*s); out.append((n, x - last)); last = x
    return start, last, out
class Guard:          # the purse for one task: a limit in ₹, and no going round in circles
    def __init__(s, limit, same=3): s.limit, s.same, s.spent, s.seen = limit, same, 0., {}
    def before(s, action, args, cost):
        k = (action, repr(sorted(args.items()))); s.seen[k] = s.seen.get(k, 0) + 1
        if s.seen[k] >= s.same: return f"stop: {action} with the same input for the {s.seen[k]}th time"
        if s.spent + cost > s.limit: return f"stop: ₹{s.spent + cost:.2f} would be over ₹{s.limit:.2f}"
        s.spent += cost; return None
if __name__ == "__main__":
    a = {"large": (30000, 3000, 220, 80, 400), "small": (10000, 1000, 100, 9, 45)}; b = {"large": (40000, 5400, 210, 80, 400), "small": (6000, 1000, 100, 9, 45)}; x, y, P = explain(a, b); assert abs(sum(v for _, v in P) - (y - x)) < 1e-6; print(f"₹{x:,.0f} → ₹{y:,.0f}, that's {y - x:+,.0f}:"); [print(f"  {n:25} {v:+8,.0f}") for n, v in P]; assert max(P, key=lambda p: p[1])[0] == "length of the questions"
    c = {"large": (30000, 3000, 220, 40, 200)}; assert [n for n, v in explain({"large": a["large"]}, c)[2] if abs(v) > 1e-9] == ["prices"]; print("only the price was halved: only “prices” changes")
    G = Guard(5.); r = [G.before("search", dict(q="refund"), .4) for _ in range(4)]; assert r[:2] == [None, None] and "3th" in r[2]; print(r[2].replace("3th", "3rd")); G = Guard(2.); n = 0
    while G.before("step", dict(i=n), .3) is None: n += 1
    assert n == 6 and G.spent <= 2.; print(f"purse of ₹2: stopped after {n} steps with ₹{G.spent:.2f} spent, before it was exceeded")
