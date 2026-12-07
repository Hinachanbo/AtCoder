import random
from _load import load

m = load("graph/dijkstra")
INF = m.INF
random.seed(1)


def brute(n, edges, starts):
    d = [INF] * n
    for s in starts:
        d[s] = 0
    for _ in range(n):
        for u, v, c in edges:
            if d[u] + c < d[v]:
                d[v] = d[u] + c
    return d


for _ in range(1500):
    n = random.randint(1, 8)
    mm = random.randint(0, 16)
    zero_one = random.random() < 0.3
    edges = [(random.randrange(n), random.randrange(n), random.randint(0, 1) if zero_one else random.randint(0, 20))
             for _ in range(mm)]
    adj = [[] for _ in range(n)]
    for u, v, c in edges:
        adj[u].append((v, c))
    s = random.randrange(n)
    exp = brute(n, edges, [s])
    assert m.dijkstra(n, adj, s) == exp
    dist, prev = m.dijkstra_with_prev(n, adj, s)
    assert dist == exp
    cost = {}
    for u, v, c in edges:
        cost[(u, v)] = min(cost.get((u, v), INF), c)
    for t in range(n):
        if dist[t] == INF:
            assert prev[t] == -1
            continue
        path = m.restore_path(prev, t)
        assert path[0] == s and path[-1] == t
        assert sum(cost[(path[i], path[i + 1])] for i in range(len(path) - 1)) == dist[t]
    starts = random.sample(range(n), random.randint(1, n))
    assert m.dijkstra(n, adj, starts) == brute(n, edges, starts)
    if zero_one:
        assert m.bfs01(n, adj, s) == exp
        assert m.bfs01(n, adj, starts) == brute(n, edges, starts)
print("ok")
