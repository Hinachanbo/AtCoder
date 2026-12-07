def _farthest(g, s, weighted):
    # s から最も遠い頂点と距離、親配列を返す（非再帰）
    n = len(g)
    dist = [-1] * n
    par = [-1] * n
    dist[s] = 0
    stack = [s]
    best = s
    if weighted:
        while stack:
            v = stack.pop()
            dv = dist[v]
            if dv > dist[best]:
                best = v
            for to, w in g[v]:
                if dist[to] == -1 and to != s:
                    dist[to] = dv + w
                    par[to] = v
                    stack.append(to)
    else:
        while stack:
            v = stack.pop()
            dv = dist[v]
            if dv > dist[best]:
                best = v
            for to in g[v]:
                if dist[to] == -1:
                    dist[to] = dv + 1
                    par[to] = v
                    stack.append(to)
    return best, dist, par


def tree_diameter(g, weighted=False, start=0):
    """
    木の直径  O(N)。非再帰。

    g: 隣接リスト
       weighted=False なら g[v] = [to, ...]
       weighted=True  なら g[v] = [(to, w), ...]   （w は非負。0 も可）
    戻り値: (直径の長さ, 直径をなすパスの頂点列)
       パスの両端が直径の端点。頂点数 1 なら (0, [start])。
    森のときは start を含む連結成分の直径を返す。

    d, path = tree_diameter(g)
    u, v = path[0], path[-1]
    直径の中心（半径）: 重みなしなら path[len(path) // 2]

    各頂点から最も遠い頂点までの距離（離心数）は max(dist_u[v], dist_v[v])。
    tree_eccentricity(g) を使う。

    使用例:
    """
    u, _, _ = _farthest(g, start, weighted)
    v, dist, par = _farthest(g, u, weighted)
    path = [v]
    x = v
    while par[x] != -1:
        x = par[x]
        path.append(x)
    path.reverse()
    return dist[v], path


def tree_eccentricity(g, weighted=False):
    """
    各頂点について、最も遠い頂点までの距離を返す  O(N)。連結な木であること。
    （直径の両端 u, v からの距離の大きい方）
    """
    u, _, _ = _farthest(g, 0, weighted)
    v, du, _ = _farthest(g, u, weighted)
    _, dv, _ = _farthest(g, v, weighted)
    return [a if a > b else b for a, b in zip(du, dv)]
