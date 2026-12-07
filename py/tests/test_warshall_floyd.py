import random
from _load import load

m = load("graph/warshall_floyd")
INF = m.INF
random.seed(3)


def make(n, edges):
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, c in edges:
        d[u][v] = min(d[u][v], c)
    return d


def brute(n, edges):
    res = []
    for s in range(n):
        d = [INF] * n
        d[s] = 0
        for _ in range(n):
            for u, v, c in edges:
                if d[u] != INF and d[u] + c < d[v]:
                    d[v] = d[u] + c
        res.append(d)
    return res


for _ in range(800):
    n = random.randint(1, 7)
    mm = random.randint(0, 14)
    # 負辺ありだが負閉路なし: ポテンシャルを使って作る
    p = [random.randint(-5, 5) for _ in range(n)]
    edges = []
    for _ in range(mm):
        u, v = random.randrange(n), random.randrange(n)
        edges.append((u, v, random.randint(0, 9) + p[v] - p[u]))
    exp = brute(n, edges)
    d = make(n, edges)
    assert m.warshall_floyd(d) is d
    assert d == exp
    assert all(d[i][i] == 0 for i in range(n))
    d2 = make(n, edges)
    nxt = m.warshall_floyd_with_next(d2)
    assert d2 == exp
    w = make(n, edges)
    for s in range(n):
        for t in range(n):
            path = m.restore_path(nxt, s, t)
            if exp[s][t] == INF:
                assert path is None
            else:
                assert path[0] == s and path[-1] == t
                assert sum(w[path[i]][path[i + 1]] for i in range(len(path) - 1)) == exp[s][t]
    # 辺の追加
    for _ in range(3):
        u, v = random.randrange(n), random.randrange(n)
        directed = random.random() < 0.5
        if directed:
            c = random.randint(0, 9) + p[v] - p[u]
            edges.append((u, v, c))
        else:
            c = random.randint(abs(p[v] - p[u]), 12)
            edges.append((u, v, c))
            edges.append((v, u, c))
        m.add_edge(d, u, v, c, directed=directed)
        assert d == brute(n, edges)

# 負閉路の検出
d = make(3, [(0, 1, 1), (1, 2, -3), (2, 0, 1)])
m.warshall_floyd(d)
assert any(d[i][i] < 0 for i in range(3))
print("ok")
