def rerooting(n, edges, merge, e, put_edge, put_vertex):
    """
    全方位木DP（rerooting）  O(N)（merge などの呼び出し回数）。非再帰。
    「各頂点を根としたときの木DPの値」を全頂点について求める。

    n     : 頂点数
    edges : 辺のリスト [(u, v), ...]（N-1 本。辺番号 = リスト内の位置）
    木DPを次の形で書く（v を根とする部分木の値を dp[v] とする）:

        dp[v] = put_vertex( merge( put_edge(dp[c1], v, c1, i1), put_edge(dp[c2], v, c2, i2), ... ), v )

    merge(a, b)             : 子からの寄与どうしをまとめる演算（可換・結合的であること）
    e                       : merge の単位元（子が無いときの値）
    put_edge(x, p, c, i)    : 子 c の値 x = dp[c] を、辺 i (p-c) を通して親 p へ渡す値に変換する
    put_vertex(x, v)        : 子の寄与をまとめた値 x に、頂点 v 自身の情報を加えて dp[v] にする

    戻り値: ans[v] = v を根としたときの dp[v]

    例1: 各頂点から最も遠い頂点までの距離（辺の重み w[i]）
        ans = rerooting(n, edges, max, 0,
                        lambda x, p, c, i: x + w[i],
                        lambda x, v: x)
    例2: 各頂点を根としたときの、全頂点までの距離の総和   値 = (距離和, 頂点数)
        merge = lambda a, b: (a[0] + b[0], a[1] + b[1])
        put_edge = lambda x, p, c, i: (x[0] + x[1], x[1])
        put_vertex = lambda x, v: (x[0], x[1] + 1)
        ans = rerooting(n, edges, merge, (0, 0), put_edge, put_vertex)
    例3: 部分木の塗り方の数（EDPC V）
        merge = lambda a, b: a * b % M
        put_edge = lambda x, p, c, i: (x + 1) % M
        put_vertex = lambda x, v: x

    使用例:
    """
    if n == 0:
        return []
    # 隣接リスト（相手頂点と辺番号を別配列で持つ）
    adj = [[] for _ in range(n)]
    adj_id = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append(v)
        adj_id[u].append(i)
        adj[v].append(u)
        adj_id[v].append(i)

    root = 0
    parent = [-1] * n
    par_edge = [-1] * n
    seen = [False] * n
    seen[root] = True
    order = [root]
    for v in order:
        av = adj[v]
        ai = adj_id[v]
        for k in range(len(av)):
            to = av[k]
            if not seen[to]:
                seen[to] = True
                parent[to] = v
                par_edge[to] = ai[k]
                order.append(to)

    # 下から: sub[v] = v の部分木の dp、low[v] = 子の寄与をまとめたもの
    low = [e] * n
    sub = [e] * n
    for v in reversed(order):
        sub[v] = put_vertex(low[v], v)
        p = parent[v]
        if p != -1:
            low[p] = merge(low[p], put_edge(sub[v], p, v, par_edge[v]))

    # 上から: high[v] = 親側の部分木から v へ渡ってくる寄与
    high = [e] * n
    ans = [e] * n
    for v in order:
        av = adj[v]
        ai = adj_id[v]
        p = parent[v]
        # 子の寄与を並べる
        ch = []
        vals = []
        for k in range(len(av)):
            c = av[k]
            if c == p and ai[k] == par_edge[v]:
                continue
            ch.append(k)
            vals.append(put_edge(sub[c], v, c, ai[k]))
        m = len(ch)
        # 右からの累積
        suf = [e] * (m + 1)
        for j in range(m - 1, -1, -1):
            suf[j] = merge(vals[j], suf[j + 1])
        acc = high[v]  # 親からの寄与 + 左側の子の寄与
        for j in range(m):
            k = ch[j]
            c = av[k]
            # c 以外の全てをまとめた、v を根とする（c 側を除いた）木の dp
            x = put_vertex(merge(acc, suf[j + 1]), v)
            high[c] = put_edge(x, c, v, ai[k])
            acc = merge(acc, vals[j])
        ans[v] = put_vertex(acc, v)
    return ans
