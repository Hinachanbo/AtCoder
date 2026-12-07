def _det_mod(a, mod):
    # 行列式 mod（mod は素数でなくてよい。互除法で掃き出す）  a は破壊される
    n = len(a)
    det = 1
    for i in range(n):
        ai = a[i]
        for j in range(i + 1, n):
            aj = a[j]
            # a[i][i] と a[j][i] の互除法。a[j][i] を 0 にする
            while aj[i]:
                q = ai[i] // aj[i]
                if q:
                    for k in range(i, n):
                        ai[k] = (ai[k] - q * aj[k]) % mod
                ai, aj = aj, ai
                det = -det
            a[i] = ai
            a[j] = aj
        if ai[i] == 0:
            return 0
        det = det * ai[i] % mod
    return det % mod


def count_spanning_trees(n, edges, mod):
    """
    行列木定理: 無向グラフの全域木の個数 mod
    多重辺は区別して数える。自己ループは無視する。

    n    : 頂点数
    edges: [(u, v), ...] または [(u, v, w), ...]
           重み w を付けると「全域木に含まれる辺の重みの積」の総和になる（w = 多重度 と考えてよい）
    mod  : 法（素数でなくてよい）

    計算量: O(N^3)（素数でない mod にも対応するため互除法を使っており、log が付く）
    n == 1 のときは 1、非連結なら 0。

    使用例:
    """
    if n <= 1:
        return 1 % mod
    m = n - 1
    lap = [[0] * m for _ in range(m)]
    for e in edges:
        u = e[0]
        v = e[1]
        w = e[2] if len(e) > 2 else 1
        if u == v:
            continue
        # 頂点 n-1 の行と列を取り除いたラプラシアン
        if u < m:
            lap[u][u] += w
        if v < m:
            lap[v][v] += w
        if u < m and v < m:
            lap[u][v] -= w
            lap[v][u] -= w
    for row in lap:
        for j in range(m):
            row[j] %= mod
    return _det_mod(lap, mod)


def count_directed_spanning_trees(n, edges, root, mod, to_root=False):
    """
    行列木定理（有向版）: root を根とする有向全域木の個数 mod
    多重辺は区別して数える。自己ループは無視する。

    n      : 頂点数
    edges  : [(u, v), ...] または [(u, v, w), ...]   u → v の有向辺
    root   : 根
    mod    : 法（素数でなくてよい）
    to_root: False（既定）… 辺が根から葉の向き（根から全頂点へ到達できる。外向き木）
             True          … 辺が葉から根の向き（全頂点から根へ到達できる。内向き木）

    計算量: O(N^3)

    補足: 連結な有向オイラーグラフのオイラー閉路の個数（BEST 定理）は
          (内向き全域木の個数) × Π_v (outdeg(v) - 1)!

    使用例:
    """
    if n <= 1:
        return 1 % mod
    # root を取り除いたときの添字
    idx = [i if i < root else i - 1 for i in range(n)]
    idx[root] = -1
    m = n - 1
    lap = [[0] * m for _ in range(m)]
    for e in edges:
        u = e[0]
        v = e[1]
        w = e[2] if len(e) > 2 else 1
        if u == v:
            continue
        if to_root:
            # 各頂点（根以外）が出る辺をちょうど1本選ぶ: 出次数ラプラシアン
            u, v = v, u
        # 以下は「各頂点（根以外）が入る辺をちょうど1本選ぶ」: 入次数ラプラシアン
        iu = idx[u]
        iv = idx[v]
        if iv != -1:
            lap[iv][iv] += w
            if iu != -1:
                lap[iu][iv] -= w
    for row in lap:
        for j in range(m):
            row[j] %= mod
    return _det_mod(lap, mod)
