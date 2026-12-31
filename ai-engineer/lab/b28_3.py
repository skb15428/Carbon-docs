# Purpose: trees and graphs on shop questions: the nearest shared category of two products in a category tree, the shortest walk to a shelf in a warehouse grid (BFS against a DFS that finds a walk, not the shortest), separate delivery zones (connected components), and fastest delivery times on a road map (Dijkstra against Bellman-Ford).
import heapq, random, time
from collections import deque
parent = {"sofas": "furniture", "beds": "furniture", "3-seater": "sofas", "recliner": "sofas", "furniture": "home", "lighting": "home", "lamps": "lighting", "floor lamp": "lamps", "home": None}
def path_up(n):
    out = []
    while n: out.append(n); n = parent[n]
    return out
def shared(a, b): up = set(path_up(a)); return next(n for n in path_up(b) if n in up)   # lowest common ancestor
print(f"tree: 3-seater and recliner share “{shared('3-seater', 'recliner')}”; 3-seater and floor lamp share “{shared('3-seater', 'floor lamp')}”; depth of floor lamp {len(path_up('floor lamp')) - 1}")

def grid(n, rng, walls=.28):
    g = [[rng.random() < walls for _ in range(n)] for _ in range(n)]; g[0][0] = g[n - 1][n - 1] = False; return g
def nbrs(g, r, c):
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        rr, cc = r + dr, c + dc
        if 0 <= rr < len(g) and 0 <= cc < len(g) and not g[rr][cc]: yield rr, cc
def bfs(g, s, t):                                                              # a queue: cells in order of distance, so the first arrival is the shortest
    dist, q = {s: 0}, deque([s])
    while q:
        u = q.popleft()
        if u == t: return dist[u]
        for v in nbrs(g, *u):
            if v not in dist: dist[v] = dist[u] + 1; q.append(v)
    return None
def dfs(g, s, t):                                                              # a stack: goes deep first; finds a walk, not the shortest
    seen, st = {s: 0}, [s]
    while st:
        u = st.pop()
        if u == t: return seen[u]
        for v in nbrs(g, *u):
            if v not in seen: seen[v] = seen[u] + 1; st.append(v)
    return None
rng = random.Random(0); res = []
for _ in range(300):
    g = grid(20, rng); b, d = bfs(g, (0, 0), (19, 19)), dfs(g, (0, 0), (19, 19))
    if b is not None: res.append((b, d))
print(f"\nwarehouse 20 × 20, 28% shelves, {len(res)} grids with a way through: BFS walk {sum(b for b, _ in res) / len(res):.1f} steps on average (38 is the least possible), "
      f"DFS walk {sum(d for _, d in res) / len(res):.1f}; DFS longer in {sum(d > b for b, d in res)} of {len(res)}")

def components(n, edges):                                                     # union-find: join zones as roads are added
    root = list(range(n))
    def find(x):
        while root[x] != x: root[x] = root[root[x]]; x = root[x]
        return x
    for a, b in edges: root[find(a)] = find(b)
    return len({find(x) for x in range(n)})
def components_bfs(n, edges):
    adj = [[] for _ in range(n)]
    for a, b in edges: adj[a].append(b); adj[b].append(a)
    seen, k = set(), 0
    for s in range(n):
        if s in seen: continue
        k += 1; q = deque([s]); seen.add(s)
        while q:
            for v in adj[q.popleft()]:
                if v not in seen: seen.add(v); q.append(v)
    return k
wrong = sum(components(n, e) != components_bfs(n, e) for n, e in ((n, [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randrange(n * 2))]) for n in (rng.randrange(1, 40) for _ in range(500))))
print(f"delivery zones: union-find and BFS disagree on {wrong} of 500 random maps; 1,000 pin codes with 700 roads → {components(1000, [(rng.randrange(1000), rng.randrange(1000)) for _ in range(700)])} separate zones")

def dijkstra(adj, s):                                                         # a heap: always settle the closest place not yet settled
    dist, h = {s: 0}, [(0, s)]
    while h:
        d, u = heapq.heappop(h)
        if d > dist[u]: continue                                               # an old, longer entry
        for v, w in adj[u]:
            if d + w < dist.get(v, float("inf")): dist[v] = d + w; heapq.heappush(h, (d + w, v))
    return dist
def bellman_ford(n, edges, s):                                                # relax every road n − 1 times: slow, obviously right
    dist = {s: 0}
    for _ in range(n - 1):
        for u, v, w in edges:
            if u in dist and dist[u] + w < dist.get(v, float("inf")): dist[v] = dist[u] + w
    return dist
def roads(n, m):
    e = [(rng.randrange(n), rng.randrange(n), rng.randrange(2, 40)) for _ in range(m)]; adj = [[] for _ in range(n)]
    for u, v, w in e: adj[u].append((v, w)); adj[v].append((u, w))
    return adj, e + [(v, u, w) for u, v, w in e]
wrong = 0
for _ in range(300):
    n = rng.randrange(2, 30); adj, e = roads(n, rng.randrange(n * 3)); wrong += dijkstra(adj, 0) != bellman_ford(n, e, 0)
print(f"\nfastest delivery minutes from the warehouse: Dijkstra and Bellman-Ford disagree on {wrong} of 300 random maps")
for n in (500, 1_000, 2_000):
    adj, e = roads(n, n * 3); t0 = time.perf_counter(); dijkstra(adj, 0); t_d = time.perf_counter() - t0
    t0 = time.perf_counter(); bellman_ford(n, e, 0); print(f"  {n:5,} places, {n * 3:,} roads: Dijkstra {t_d * 1e3:5.1f} ms, Bellman-Ford {(time.perf_counter() - t0) * 1e3:7.0f} ms")
