"""
二部グラフ判定 と 補グラフ上の BFS

bipartite_coloring(n, edges)        二部グラフなら 0/1 の彩色、そうでなければ None      O(N + M)
bipartite_components(n, edges)      連結成分ごとの (色0の頂点, 色1の頂点)                O(N + M)
complement_bfs(n, g, s)             補グラフでの s からの最短距離                        O(N + M)
complement_components(n, g)         補グラフの連結成分                                   O(N + M)

補グラフ: 「元のグラフで辺が無い 2 頂点間に辺がある」グラフ。辺数は O(N^2) になりうるが、
          未訪問頂点のリストを持ち回ることで、元のグラフのサイズに比例する時間で探索できる。

使用例:
"""


def bipartite_coloring(n, edges):
    """
    無向グラフが二部グラフなら、各頂点の色（0 or 1）のリストを返す。二部グラフでなければ None。
    各連結成分で、番号が最小の頂点の色が 0 になる。
    """
    g = [[] for _ in range(n)]
    for u, v in edges:
        g[u].append(v)
        g[v].append(u)
    color = [-1] * n
    for s in range(n):
        if color[s] >= 0:
            continue
        color[s] = 0
        que = [s]
        for v in que:
            c = color[v] ^ 1
            for u in g[v]:
                if color[u] < 0:
                    color[u] = c
                    que.append(u)
                elif color[u] != c:
                    return None
    return color


def bipartite_components(n, edges):
    """
    二部グラフなら、連結成分ごとに (色 0 の頂点リスト, 色 1 の頂点リスト) を並べたリストを返す。
    二部グラフでなければ None。
    「各成分で色を反転するかどうか」を選ぶ DP（部分和など）に使う。
    """
    g = [[] for _ in range(n)]
    for u, v in edges:
        g[u].append(v)
        g[v].append(u)
    color = [-1] * n
    res = []
    for s in range(n):
        if color[s] >= 0:
            continue
        color[s] = 0
        que = [s]
        for v in que:
            c = color[v] ^ 1
            for u in g[v]:
                if color[u] < 0:
                    color[u] = c
                    que.append(u)
                elif color[u] != c:
                    return None
        res.append(([v for v in que if color[v] == 0], [v for v in que if color[v] == 1]))
    return res


def complement_bfs(n, g, s):
    """
    補グラフ上で s からの最短距離（辺数）を求める。到達できない頂点は -1。
    g: 元のグラフの隣接リスト（無向なら両方向に入れておく）
       有向の場合は「v から u への辺が元のグラフに無いとき v → u に進める」として扱う。
    """
    dist = [-1] * n
    dist[s] = 0
    rest = [v for v in range(n) if v != s]
    mark = [-1] * n
    que = [s]
    for v in que:
        if not rest:
            break
        for u in g[v]:
            mark[u] = v
        d = dist[v] + 1
        nxt = []
        for u in rest:
            if mark[u] == v:
                nxt.append(u)
            else:
                dist[u] = d
                que.append(u)
        rest = nxt
    return dist


def complement_components(n, g):
    """
    補グラフの連結成分。g は元の無向グラフの隣接リスト。
    戻り値: 連結成分ごとの頂点リストのリスト
    """
    rest = list(range(n))
    mark = [-1] * n
    res = []
    while rest:
        s = rest.pop()
        que = [s]
        for v in que:
            if not rest:
                break
            for u in g[v]:
                mark[u] = v
            nxt = []
            for u in rest:
                if mark[u] == v:
                    nxt.append(u)
                else:
                    que.append(u)
            rest = nxt
        res.append(que)
    return res
