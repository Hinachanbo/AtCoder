def knuth_optimization(n, cost, need_opt=False):
    """
    Knuth-Yao の高速化（区間 DP を O(N^3) → O(N^2)）

    区間 [i, j)（0 <= i < j <= n）について
        dp[i][j] = 0                                              (j - i == 1)
        dp[i][j] = min_{i < k < j} (dp[i][k] + dp[k][j]) + cost(i, j)   (j - i >= 2)
    を計算する。

    前提: cost が Monge（四辺形不等式  cost(a,c) + cost(b,d) <= cost(a,d) + cost(b,c)  (a<=b<=c<=d)）
          かつ区間の包含について単調（[b,c) ⊂ [a,d) なら cost(b,c) <= cost(a,d)）。
          例: cost(i, j) = a[i] + ... + a[j-1]（隣り合う山をまとめるコスト、最適二分探索木）

    n        : 要素数
    cost(i, j): 区間 [i, j) をまとめるコスト
    need_opt : True なら (dp, opt) を返す。opt[i][j] は最適な分割位置 k（復元用）

    戻り値: dp（(n+1) x (n+1) の2次元リスト）。答えは dp[0][n]
    計算量: O(N^2)

    使用例:
    """
    INF = float("inf")
    dp = [[0] * (n + 1) for _ in range(n + 1)]
    opt = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(n):
        opt[i][i + 1] = i
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length
            # 最適な分割位置は opt[i][j-1] <= k <= opt[i+1][j] の範囲にある
            lo = opt[i][j - 1]
            if lo <= i:
                lo = i + 1
            hi = opt[i + 1][j]
            if hi >= j:
                hi = j - 1
            best = INF
            bk = lo
            di = dp[i]
            for k in range(lo, hi + 1):
                v = di[k] + dp[k][j]
                if v < best:
                    best = v
                    bk = k
            di[j] = best + cost(i, j)
            opt[i][j] = bk
    if need_opt:
        return dp, opt
    return dp
