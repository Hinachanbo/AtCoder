import random
from _load import load

m = load("graph/bellman_ford")
INF = m.INF
random.seed(2)


def brute(n, edges, s):
    # 到達可能性と「負閉路上の頂点」を Warshall-Floyd 風に求める
    reach = [[i == j for j in range(n)] for i in range(n)]
    for u, v, c in edges:
        reach[u][v] = True
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if reach[i][k] and reach[k][j]:
                    reach[i][j] = True
    # 頂点 u が負閉路上にあるか: u から u へのちょうど 1..n 辺の歩道の最小コストが負
    neg = [False] * n
    for u in range(n):
        dp = [INF] * n
        dp[u] = 0
        for _ in range(n):
            nd = [INF] * n
            for a, b, c in edges:
                if dp[a] != INF and dp[a] + c < nd[b]:
                    nd[b] = dp[a] + c
            if nd[u] < 0:
                neg[u] = True
            dp = [min(x, y) for x, y in zip(dp, nd)]
    # n-1 辺以下の歩道の最小コスト
    d = [INF] * n
    d[s] = 0
    for _ in range(n - 1):
        nd = d[:]
        for a, b, c in edges:
            if d[a] != INF and d[a] + c < nd[b]:
                nd[b] = d[a] + c
        d = nd
    res = []
    for v in range(n):
        if not reach[s][v]:
            res.append(INF)
        elif any(neg[u] and reach[s][u] and reach[u][v] for u in range(n)):
            res.append(-INF)
        else:
            res.append(d[v])
    return res, any(neg)


cnt_neg = 0
for _ in range(2000):
    n = random.randint(1, 7)
    mm = random.randint(0, 12)
    lo = random.choice([-3, -1, 0, -10])
    edges = [(random.randrange(n), random.randrange(n), random.randint(lo, 10)) for _ in range(mm)]
    s = random.randrange(n)
    exp, anyneg = brute(n, edges, s)
    assert m.bellman_ford(n, edges, s) == exp, (n, edges, s)
    assert m.has_negative_cycle(n, edges) == anyneg
    cnt_neg += anyneg
assert cnt_neg > 50
print("ok")
