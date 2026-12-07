INF = 1 << 60


def bellman_ford(n, edges, s):
    """
    Bellman-Ford 法（単一始点最短路、負辺あり）  O(N M)

    edges  : [(u, v, 重み), ...]  有向辺 u -> v
    戻り値 : dist
               到達不能                     -> INF  (1 << 60)
               負閉路を経由していくらでも小さくできる -> -INF
               それ以外                     -> 最短距離

    dist = bellman_ford(n, edges, 0)
    if dist[t] == -INF: ...   # 始点から t への経路上に負閉路がある

    最長路を求めたいときは重みを符号反転して使う。

    使用例:
    """
    dist = [INF] * n
    dist[s] = 0
    for _ in range(n - 1):
        updated = False
        for u, v, c in edges:
            du = dist[u]
            if du != INF and du + c < dist[v]:
                dist[v] = du + c
                updated = True
        if not updated:
            return dist
    # まだ更新できる頂点は負閉路の影響下。そこから到達できる頂点へ -INF を伝播する
    NINF = -INF
    for _ in range(n):
        updated = False
        for u, v, c in edges:
            du = dist[u]
            if du == INF:
                continue
            if du == NINF:
                if dist[v] != NINF:
                    dist[v] = NINF
                    updated = True
            elif du + c < dist[v]:
                dist[v] = NINF
                updated = True
        if not updated:
            break
    return dist


def has_negative_cycle(n, edges):
    """グラフ全体のどこかに負閉路があるか  O(N M)"""
    dist = [0] * n
    for _ in range(n):
        updated = False
        for u, v, c in edges:
            if dist[u] + c < dist[v]:
                dist[v] = dist[u] + c
                updated = True
        if not updated:
            return False
    return True
