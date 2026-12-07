"""
Monotone Minima と、それを使う DP 高速化（すべて非再帰）

monotone_minima(h, w, f)
    h × w の行列 A[i][j] = f(i, j) で「各行の最小値をとる列（最も左）」が行について単調非減少のとき、
    各行の (最小値をとる列のリスト, 最小値のリスト) を返す。f の呼び出し O((H + W) log H) 回
    Monge 行列（A[i][j] + A[i+1][j+1] <= A[i][j+1] + A[i+1][j]）ならこの条件を満たす。

divide_and_conquer_dp(dp, cost)
    分割統治 DP 最適化の1段分。
      new[j] = min_{0 <= i < j} dp[i] + cost(i, j)   （j = 1..n、n = len(dp) - 1）
    を、最適な i が j について単調非減少のとき O(N log N) 回の cost 呼び出しで求める。
    new[0] = INF。dp[i] が INF（= float("inf")）の i は遷移元にしない。
    「N 個を K 個の区間に分ける最小コスト」なら dp = [0, INF, ...] から K 回適用する。

min_plus_convolution_convex(a, b)
    c[k] = min_{i+j=k} a[i] + b[j]。b が下に凸（b[j+1] - b[j] が単調非減少）のとき O((N+M) log(N+M))
    a は任意。max-plus で上に凸の場合は符号を反転して使う。

使用例:
"""

INF = float("inf")


def monotone_minima(h, w, f):
    idx = [0] * h
    val = [None] * h
    # (行の範囲 [top, bottom), 列の範囲 [left, right])
    stack = [(0, h, 0, w - 1)]
    while stack:
        top, bottom, left, right = stack.pop()
        if top >= bottom:
            continue
        mid = (top + bottom) >> 1
        best = left
        bv = f(mid, left)
        for j in range(left + 1, right + 1):
            v = f(mid, j)
            if v < bv:
                bv = v
                best = j
        idx[mid] = best
        val[mid] = bv
        stack.append((top, mid, left, best))
        stack.append((mid + 1, bottom, best, right))
    return idx, val


def divide_and_conquer_dp(dp, cost):
    n = len(dp) - 1
    new = [INF] * (n + 1)
    # (j の範囲 [lo, hi), 最適な i の範囲 [optlo, opthi])
    stack = [(1, n + 1, 0, n - 1)]
    while stack:
        lo, hi, optlo, opthi = stack.pop()
        if lo >= hi:
            continue
        mid = (lo + hi) >> 1
        best = optlo
        bv = INF
        for i in range(optlo, min(mid - 1, opthi) + 1):
            if dp[i] == INF:
                continue
            v = dp[i] + cost(i, mid)
            if v < bv:
                bv = v
                best = i
        new[mid] = bv
        if bv == INF:
            # mid への遷移元が無い: 範囲を絞らずに続ける
            stack.append((lo, mid, optlo, opthi))
            stack.append((mid + 1, hi, optlo, opthi))
        else:
            stack.append((lo, mid, optlo, best))
            stack.append((mid + 1, hi, best, opthi))
    return new


def min_plus_convolution_convex(a, b):
    n = len(a)
    m = len(b)
    if n == 0 or m == 0:
        return []

    # 行 k・列 i の値は a[i] + b[k-i]。j = k-i が範囲外の列は有効な列より必ず大きくなるようにし、
    # i が小さすぎる側（j >= m）は i が大きいほど小さく、i が大きすぎる側（j < 0）は最大としておくと、
    # 最小値の位置が単調になる
    def f(k, i):
        j = k - i
        if j < 0:
            return (2, 0)
        if j >= m:
            return (1, -i)
        return (0, a[i] + b[j])

    _, val = monotone_minima(n + m - 1, n, f)
    return [v[1] for v in val]
