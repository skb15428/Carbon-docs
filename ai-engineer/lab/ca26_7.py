# Purpose: a cluster with 4,096 cards costs ₹8 lakh an hour, whether it's calculating or not. Where does the money go? From 100 down to what really makes the model better. And which repair brings how much a month?
CARDS, PRICE, HOURS = 4096, 198, 24 * 30
LOSS = [("nobody's put anything on them", .92, .97), ("free, but in crumbs", .95, .985), ("noticing, fetching a new one, starting", .955, .992), ("calculated for nothing since the last state", .965, .995), ("waiting while it's being saved", .97, .998), ("waiting for the slowest one", .93, .97), ("waiting for data", .98, .999), ("waiting for the network", .86, .92)]          # (what's left over after it: as usual, well run)
def fall(k): x = 1.; out = []; [out.append((n, x, x := x * L[k])) for n, *L in LOSS]; return out
if __name__ == "__main__":
    full = CARDS * PRICE * HOURS; A, B = fall(0), fall(1); print(f"{CARDS:,} cards × ₹{PRICE} × {HOURS} hours = ₹{full / 1e7:.1f} crore a month\n\nwhat gets lost                              | as usual: left | well run: left | difference a month"); 
    for (n, a, b), (_, c, d), (_, x, y) in zip(A, B, LOSS): print(f"{n:44}| {b:14.0%} | {d:14.0%} | ₹{full * (y - x) / x * A[-1][2] / 1e7:.1f} crore")
    u, w = A[-1][2], B[-1][2]; print(f"\nuseful: {u:.0%} or {w:.0%} → the same training takes {u / w:.0%} of the time, or: ₹{full * (w - u) / 1e7:.1f} crore a month more model for the same bill"); print(f"three people who look after it: ₹{3 * 4e5 / 1e7:.2f} crore a month")
