import random
from _load import load

m = load("graph/min_cost_flow")
random.seed(12)
INF = 1 << 60


def brute(n, edges, s, t, limit):
    # Bellman-Ford による最短路反復（1 ずつ流す）。流量ごとの最小コストを返す
    to, cap, cost, g = [], [], [], [[] for _ in range(n)]
    for u, v, c, w in edges:
        g[u].append(len(to)); to.append(v); cap.append(c); cost.append(w)
        g[v].append(len(to)); to.append(u); cap.append(0); cost.append(-w)
    res = [0]
    while len(res) - 1 < limit:
        d = [INF] * n
        pe = [-1] * n
        d[s] = 0
        for _ in range(n):
            for v in range(n):
                if d[v] == INF:
                    continue
                for e in g[v]:
                    if cap[e] and d[v] + cost[e] < d[to[e]]:
                        d[to[e]] = d[v] + cost[e]
                        pe[to[e]] = e
        if d[t] == INF:
            break
        v = t
        while v != s:
            e = pe[v]
            cap[e] -= 1
            cap[e ^ 1] += 1
            v = to[e ^ 1]
        res.append(res[-1] + d[t])
    return res


for it in range(2500):
    n = random.randint(2, 7)
    mm = random.randint(0, 12)
    neg = random.random() < 0.5
    edges = []
    for _ in range(mm):
        u, v = random.randrange(n), random.randrange(n)
        if neg:
            # 負辺あり・負閉路なし（DAG）
            if u == v:
                continue
            u, v = min(u, v), max(u, v)
            edges.append((u, v, random.randint(0, 4), random.randint(-6, 6)))
        else:
            edges.append((u, v, random.randint(0, 4), random.randint(0, 8)))
    s, t = random.sample(range(n), 2)
    if neg and s > t:
        s, t = t, s
    limit = random.choice([0, 1, 2, 3, 5, 100, 1 << 62])
    exp = brute(n, edges, s, t, limit)
    mcf = m.MinCostFlow(n)
    for i, e in enumerate(edges):
        assert mcf.add_edge(*e) == i
    if it % 2:
        sl = mcf.slope(s, t, limit)
        assert sl[0] == (0, 0) and sl[-1] == (len(exp) - 1, exp[-1])
        for i in range(len(sl) - 1):
            f0, c0 = sl[i]
            f1, c1 = sl[i + 1]
            assert f0 < f1
            for f in range(f0, f1 + 1):
                assert (c1 - c0) * (f - f0) == (exp[f] - c0) * (f1 - f0)
            if i + 2 < len(sl):
                f2, c2 = sl[i + 2]
                assert (c1 - c0) * (f2 - f1) < (c2 - c1) * (f1 - f0)  # 傾きは真に増加
    else:
        assert mcf.flow(s, t, limit) == (len(exp) - 1, exp[-1])
    bal = [0] * n
    tot = 0
    for i, (u, v, c, fl, w) in enumerate(mcf.edges()):
        assert (u, v, c, w) == edges[i] and 0 <= fl <= c
        bal[u] -= fl
        bal[v] += fl
        tot += fl * w
    f = len(exp) - 1
    assert tot == exp[-1]
    for v in range(n):
        assert bal[v] == (f if v == t else -f if v == s else 0)
print("ok")
