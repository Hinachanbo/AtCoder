INF = 1 << 60


def warshall_floyd(d):
    """
    Warshall-Floyd 法（全点対最短路）  O(N^3)

    d: N×N の隣接行列（d[i][i] = 0、辺が無いところは INF = 1 << 60）。破壊的に書き換える。
    戻り値: d 自身

    d = [[INF] * n for _ in range(n)]
    for i in range(n): d[i][i] = 0
    for u, v, c in edges: d[u][v] = min(d[u][v], c)
    warshall_floyd(d)
    負閉路があるかは any(d[i][i] < 0 for i in range(n)) で判定できる
    （負閉路があるとき、他の値は信用できない）。

    使用例:
    """
    n = len(d)
    for k in range(n):
        dk = d[k]
        for i in range(n):
            di = d[i]
            dik = di[k]
            if dik == INF:
                continue
            for j in range(n):
                t = dik + dk[j]
                if t < di[j]:
                    di[j] = t
    # 負辺があると INF + (負) が INF より小さくなるので戻す
    half = INF >> 1
    for di in d:
        for j in range(n):
            if di[j] > half:
                di[j] = INF
    return d


def add_edge(d, u, v, c, directed=False):
    """
    計算済みの距離行列 d に辺 u - v（重み c）を追加して更新する  O(N^2)
    directed=True なら有向辺 u -> v のみ
    """
    n = len(d)
    for a, b in ((u, v),) if directed else ((u, v), (v, u)):
        db = d[b]
        for i in range(n):
            di = d[i]
            if di[a] == INF:
                continue
            t = di[a] + c
            if t >= di[b]:
                continue
            for j in range(n):
                if db[j] == INF:
                    continue
                s = t + db[j]
                if s < di[j]:
                    di[j] = s
    return d


def warshall_floyd_with_next(d):
    """
    経路復元付き  O(N^3)
    戻り値: nxt   nxt[i][j] = i から j への最短路で i の次に進む頂点（到達不能は -1）
    path = restore_path(nxt, s, t)
    """
    n = len(d)
    nxt = [[j if d[i][j] < INF else -1 for j in range(n)] for i in range(n)]
    for k in range(n):
        dk = d[k]
        for i in range(n):
            di = d[i]
            dik = di[k]
            if dik == INF:
                continue
            ni = nxt[i]
            nik = ni[k]
            for j in range(n):
                t = dik + dk[j]
                if t < di[j]:
                    di[j] = t
                    ni[j] = nik
    half = INF >> 1
    for i in range(n):
        di = d[i]
        for j in range(n):
            if di[j] > half:
                di[j] = INF
                nxt[i][j] = -1
    return nxt


def restore_path(nxt, s, t):
    """s から t への最短路の頂点列（到達不能なら None）"""
    if nxt[s][t] == -1:
        return None
    path = [s]
    while s != t:
        s = nxt[s][t]
        path.append(s)
    return path
