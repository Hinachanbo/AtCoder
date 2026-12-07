from collections import deque
from heapq import heappop, heappush

INF = 1 << 60


def dijkstra(n, adj, s):
    """
    Dijkstra 法（単一始点最短路、辺の重みは非負）  O((N + M) log N)

    adj[v] = [(行き先, 重み), ...] の隣接リスト
    s      : 始点。リスト/タプルで渡すと多始点（すべて距離 0）
    戻り値 : dist（到達不能は INF = 1 << 60）

    dist = dijkstra(n, adj, 0)

    ヒープには (距離 * n + 頂点) の整数を入れている（タプルより PyPy で速い）。
    重みは整数であること。

    使用例:
    """
    dist = [INF] * n
    hq = []
    for v in ([s] if isinstance(s, int) else s):
        dist[v] = 0
        hq.append(v)
    while hq:
        d, v = divmod(heappop(hq), n)
        if dist[v] < d:
            continue
        for to, c in adj[v]:
            nd = d + c
            if nd < dist[to]:
                dist[to] = nd
                heappush(hq, nd * n + to)
    return dist


def dijkstra_with_prev(n, adj, s):
    """
    経路復元付き Dijkstra  O((N + M) log N)

    戻り値: (dist, prev)   prev[v] = 最短路で v の直前の頂点（始点・到達不能は -1）
    dist, prev = dijkstra_with_prev(n, adj, s)
    path = restore_path(prev, t)     # s から t までの頂点列
    """
    dist = [INF] * n
    prev = [-1] * n
    hq = []
    for v in ([s] if isinstance(s, int) else s):
        dist[v] = 0
        hq.append(v)
    while hq:
        d, v = divmod(heappop(hq), n)
        if dist[v] < d:
            continue
        for to, c in adj[v]:
            nd = d + c
            if nd < dist[to]:
                dist[to] = nd
                prev[to] = v
                heappush(hq, nd * n + to)
    return dist, prev


def restore_path(prev, t):
    """prev 配列から 始点 -> t の頂点列を復元する（t が到達可能であること）"""
    path = [t]
    while prev[t] != -1:
        t = prev[t]
        path.append(t)
    path.reverse()
    return path


def bfs01(n, adj, s):
    """
    01-BFS（辺の重みが 0 か 1 のときの最短路）  O(N + M)

    adj[v] = [(行き先, 重み(0 or 1)), ...]
    戻り値: dist（到達不能は INF）
    """
    dist = [INF] * n
    dq = deque()
    for v in ([s] if isinstance(s, int) else s):
        dist[v] = 0
        dq.append(v)
    while dq:
        v = dq.popleft()
        d = dist[v]
        for to, c in adj[v]:
            nd = d + c
            if nd < dist[to]:
                dist[to] = nd
                if c:
                    dq.append(to)
                else:
                    dq.appendleft(to)
    return dist
