import random
from itertools import product
from _load import load

m = load("graph/bipartite_check")
random.seed(5)

for _ in range(2000):
    n = random.randint(1, 7)
    M = random.randint(0, 9)
    edges = [(random.randrange(n), random.randrange(n)) for _ in range(M)]
    if random.random() < 0.7:
        edges = [(u, v) for u, v in edges if u != v]
    exp = any(all(c[u] != c[v] for u, v in edges) for c in product((0, 1), repeat=n))
    col = m.bipartite_coloring(n, edges)
    assert (col is not None) == exp
    comps = m.bipartite_components(n, edges)
    assert (comps is not None) == exp
    if exp:
        assert all(col[u] != col[v] for u, v in edges)
        seen = []
        for a, b in comps:
            assert all(col[v] == 0 for v in a) and all(col[v] == 1 for v in b)
            assert min(a + b) == a[0] or min(a + b) in a
            seen += a + b
        assert sorted(seen) == list(range(n))

    # 補グラフ
    es = set()
    for u, v in edges:
        if u != v:
            es.add((u, v))
            es.add((v, u))
    g = [[] for _ in range(n)]
    for u, v in es:
        g[u].append(v)
    s = random.randrange(n)
    dist = [-1] * n
    dist[s] = 0
    que = [s]
    for v in que:
        for u in range(n):
            if u != v and (v, u) not in es and dist[u] < 0:
                dist[u] = dist[v] + 1
                que.append(u)
    assert m.complement_bfs(n, g, s) == dist
    comps = m.complement_components(n, g)
    assert sorted(v for c in comps for v in c) == list(range(n))
    cid = [0] * n
    for i, c in enumerate(comps):
        for v in c:
            cid[v] = i
    for a in range(n):
        d = [-1] * n
        d[a] = 0
        que = [a]
        for v in que:
            for u in range(n):
                if u != v and (v, u) not in es and d[u] < 0:
                    d[u] = 0
                    que.append(u)
        for b in range(n):
            assert (d[b] == 0) == (cid[a] == cid[b])

n = 200000
edges = [(i, i + 1) for i in range(n - 1)]
col = m.bipartite_coloring(n, edges)
assert col == [i & 1 for i in range(n)]
g = [[] for _ in range(n)]
for u, v in edges:
    g[u].append(v)
    g[v].append(u)
d = m.complement_bfs(n, g, 0)
assert d[1] == 2 and d[2] == 1 and d[n - 1] == 1
assert len(m.complement_components(n, g)) == 1
print("ok")
