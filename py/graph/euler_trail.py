def euler_trail(n, edges, directed=False, circuit=False, start=None):
    """
    オイラー路（すべての辺をちょうど 1 回ずつ通る道）を 1 つ求める。O(N + M)、非再帰（Hierholzer）
    多重辺・自己ループがあってもよい。辺のない頂点（孤立点）は無視される。

    n       : 頂点数
    edges   : [(u, v), ...]
    directed: 有向グラフなら True
    circuit : True なら閉路（始点 = 終点）に限る
    start   : 始点を指定したいとき（指定した頂点から始まるものが無ければ None を返す）

    戻り値: (頂点列, 辺番号列) または 存在しなければ None
            頂点列の長さは M + 1、辺番号列の長さは M。
            i 番目に通る辺は edges[辺番号列[i]] で、頂点列[i] から 頂点列[i + 1] へ進む。
            M = 0 のときは ([始点], [])（始点は start、指定が無ければ 0）

    存在条件:
      無向: 辺のある部分が連結で、次数が奇数の頂点が 0 個（閉路）または 2 個（その 2 頂点が両端）
      有向: 辺のある部分が連結で、全頂点で 入次数 = 出次数（閉路）、
            または 出 - 入 = 1 の頂点（始点）と 入 - 出 = 1 の頂点（終点）が 1 つずつで残りは等しい

    使用例:
    """
    m = len(edges)
    if m == 0:
        return ([0 if start is None else start], [])
    gt = [[] for _ in range(n)]
    ge = [[] for _ in range(n)]
    deg = [0] * n
    if directed:
        for i, (u, v) in enumerate(edges):
            gt[u].append(v)
            ge[u].append(i)
            deg[u] += 1
            deg[v] -= 1
        s = -1
        cnt_end = 0
        for v in range(n):
            d = deg[v]
            if d == 1:
                if s >= 0:
                    return None
                s = v
            elif d == -1:
                cnt_end += 1
            elif d != 0:
                return None
        if (s >= 0) != (cnt_end == 1) or cnt_end > 1:
            return None
        if s >= 0:
            if circuit or (start is not None and start != s):
                return None
        else:
            s = edges[0][0] if start is None else start
    else:
        for i, (u, v) in enumerate(edges):
            gt[u].append(v)
            ge[u].append(i)
            gt[v].append(u)
            ge[v].append(i)
            deg[u] += 1
            deg[v] += 1
        odd = [v for v in range(n) if deg[v] & 1]
        if len(odd) == 0:
            s = edges[0][0] if start is None else start
        elif len(odd) == 2 and not circuit:
            if start is None:
                s = odd[0]
            elif start in odd:
                s = start
            else:
                return None
        else:
            return None
    if not gt[s]:
        return None

    used = [False] * m
    it = [0] * n
    st_v = [s]
    st_e = [-1]
    res_v = []
    res_e = []
    while st_v:
        v = st_v[-1]
        gv = ge[v]
        i = it[v]
        k = len(gv)
        while i < k and used[gv[i]]:
            i += 1
        if i < k:
            e = gv[i]
            used[e] = True
            it[v] = i + 1
            st_v.append(gt[v][i])
            st_e.append(e)
        else:
            it[v] = i
            res_v.append(st_v.pop())
            res_e.append(st_e.pop())
    # 辺のある部分が非連結だと、通れない辺が残る
    if len(res_v) != m + 1:
        return None
    res_v.reverse()
    res_e.reverse()
    return (res_v, res_e[1:])
