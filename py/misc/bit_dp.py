"""
bit 全探索・bitDP の道具

subsets(mask)                 mask の部分集合を列挙
supersets(mask, n)            mask を含む集合を列挙
combinations_mask(n, k)       n 個から k 個選ぶ集合を列挙
tsp(dist, ...)                巡回セールスマン問題                O(2^N N^2)
chromatic_number(n, edges)    彩色数                              O(2^N N)
max_independent_set(n, edges) 最大独立集合（N <= 40 程度）
max_clique(n, edges)          最大クリーク（N <= 40 程度）

よく使うイディオム:
  S の部分集合 T を大きい順に（空集合も含めて）列挙         合計 O(3^N)
      T = S
      while True:
          ...
          if T == 0: break
          T = (T - 1) & S
  S の要素を列挙
      x = S
      while x:
          b = x & -x              # 最下位ビット
          i = b.bit_length() - 1  # その番号
          x ^= b
  要素数          S.bit_count()   （PyPy 3.11 / Python 3.10 以降）

使用例:
"""

INF = 1 << 60


def subsets(mask):
    """mask の部分集合を大きい順にすべて列挙する（mask 自身と 0 を含む）"""
    t = mask
    while True:
        yield t
        if t == 0:
            return
        t = (t - 1) & mask


def supersets(mask, n):
    """mask を含む {0..n-1} の部分集合を小さい順にすべて列挙する"""
    full = (1 << n) - 1
    t = mask
    while True:
        yield t
        if t == full:
            return
        t = (t + 1) | mask


def combinations_mask(n, k):
    """{0..n-1} の部分集合のうち要素数がちょうど k のものを小さい順に列挙する"""
    if k == 0:
        yield 0
        return
    if k > n:
        return
    t = (1 << k) - 1
    lim = 1 << n
    while t < lim:
        yield t
        x = t & -t
        y = t + x
        t = ((t & ~y) // x >> 1) | y


def tsp(dist, start=0, cycle=True):
    """
    巡回セールスマン問題  O(2^N N^2)（N <= 17 程度）
    dist[i][j]: i から j への移動コスト（行けないなら INF 以上の値）
    start から出発して全頂点をちょうど 1 回ずつ訪れる最小コスト。
    cycle=True なら最後に start に戻る。cycle=False なら戻らない（どこで終わってもよい）。
    不可能なら INF を返す。

    dp を使いまわしたいときは tsp_table を使う。
    """
    n = len(dist)
    if n == 1:
        return 0
    dp = tsp_table(dist, start)
    full = (1 << n) - 1
    base = full * n
    res = INF
    for v in range(n):
        d = dp[base + v]
        if d >= INF:
            continue
        if cycle:
            d += dist[v][start]
        if d < res:
            res = d
    return res


def tsp_table(dist, start=0):
    """
    dp[S * n + v] = start から出発して集合 S の頂点をちょうど 1 回ずつ訪れ、いま v にいるときの最小コスト
    （S は start と v を含む。到達不能は INF）
    """
    n = len(dist)
    dp = [INF] * ((1 << n) * n)
    dp[(1 << start) * n + start] = 0
    for s in range(1 << n):
        if not (s >> start) & 1:
            continue
        base = s * n
        for v in range(n):
            d = dp[base + v]
            if d >= INF:
                continue
            dv = dist[v]
            for u in range(n):
                if (s >> u) & 1:
                    continue
                nd = d + dv[u]
                k = (s | (1 << u)) * n + u
                if nd < dp[k]:
                    dp[k] = nd
    return dp


def _adj_masks(n, edges):
    adj = [0] * n
    for u, v in edges:
        if u != v:
            adj[u] |= 1 << v
            adj[v] |= 1 << u
    return adj


def chromatic_number(n, edges):
    """
    彩色数（隣接する頂点が異なる色になるように塗るのに必要な最小の色数）  O(2^N N)（N <= 20 程度）
    包除原理: 「独立集合 k 個で全体を覆えるか」を k = 1, 2, ... と試す。
    自己ループは無視する。n = 0 なら 0。
    """
    if n == 0:
        return 0
    # 個数は巨大になるので素数 mod で数える（積が 64bit に収まるよう 2^31 - 1 を使う）
    mod = (1 << 31) - 1
    adj = _adj_masks(n, edges)
    size = 1 << n
    # ind[S] = S の部分集合である独立集合の個数（空集合を含む）
    ind = [0] * size
    ind[0] = 1
    for s in range(1, size):
        b = s & -s
        v = b.bit_length() - 1
        t = s ^ b
        ind[s] = ind[t] + ind[t & ~adj[v]]
    # sign[S] = (-1)^(n - |S|)
    sign = [0] * size
    sign[0] = -1 if n & 1 else 1
    for s in range(1, size):
        sign[s] = -sign[s & (s - 1)]
    cur = [1] * size
    for k in range(1, n + 1):
        total = 0
        for s in range(size):
            c = cur[s] * ind[s] % mod
            cur[s] = c
            total += c if sign[s] > 0 else -c
        if total % mod:
            return k
    return n


def max_independent_set(n, edges):
    """
    最大独立集合（どの 2 頂点も隣接しない頂点集合で最大のもの）
    分枝限定。N <= 40 程度なら実用的（最悪 O(1.38^N) 程度）
    戻り値: 頂点のリスト（昇順）。サイズは len() で。
    自己ループは無視する。
    再帰を使うが、深さは N 以下。
    """
    adj = _adj_masks(n, edges)

    def rec(mask):
        # 次数 1 以下の頂点は取って損をしないので、取れるだけ取る
        chosen = 0
        while mask:
            best = -1
            bestd = -1
            x = mask
            took = False
            while x:
                b = x & -x
                v = b.bit_length() - 1
                x ^= b
                d = (adj[v] & mask).bit_count()
                if d <= 1:
                    chosen |= b
                    mask &= ~(adj[v] | b)
                    took = True
                    break
                if d > bestd:
                    bestd = d
                    best = v
            if took:
                continue
            # 次数最大の頂点 best を「取る」か「取らない」かで分岐
            b = 1 << best
            r1 = rec(mask & ~(adj[best] | b)) | b
            if bestd == 2:
                # 全頂点の次数が 2（閉路の集まり）のとき、取って損はしない
                return chosen | r1
            r2 = rec(mask & ~b)
            return chosen | (r1 if r1.bit_count() >= r2.bit_count() else r2)
        return chosen

    res = rec((1 << n) - 1)
    return [v for v in range(n) if (res >> v) & 1]


def max_clique(n, edges):
    """
    最大クリーク（どの 2 頂点も隣接する頂点集合で最大のもの）。補グラフの最大独立集合として求める。
    戻り値: 頂点のリスト（昇順）
    """
    has = [[False] * n for _ in range(n)]
    for u, v in edges:
        has[u][v] = has[v][u] = True
    comp = [(u, v) for u in range(n) for v in range(u + 1, n) if not has[u][v]]
    return max_independent_set(n, comp)
