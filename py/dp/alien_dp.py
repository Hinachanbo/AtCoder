def alien_dp(k, solve, lo, hi, maximize=False):
    """
    Alien DP（ラグランジュ緩和 / WQS 二分探索）の雛形
    「ちょうど k 個使う」という制約付きの最適値 f(k) を、
    「1個使うごとにペナルティ λ を払う（個数は自由）」問題を O(log(hi - lo)) 回解いて求める。

    前提: f(k) が k について凸（最小化のとき）／凹（最大化のとき）であること。
          f の値は整数であること（λ を整数で二分探索するため）。

    k       : 使う個数
    solve(λ): ペナルティ λ のもとで個数制約なしの問題を解き、(最適値, そのときの個数) を返す
                最小化: min( コスト + λ * 個数 )
                最大化: max( スコア - λ * 個数 )
              最適解が複数あるときの個数はどれを返してもよい。
    lo, hi  : λ の探索範囲（整数、両端含む）。
              f の隣り合う差 |f(j+1) - f(j)| の最大値を D として lo = -D, hi = D にとれば十分。
    maximize: 最大化なら True

    戻り値: f(k)
    計算量: solve を O(log(hi - lo)) 回呼ぶ

    例: 長さ n の列を「ちょうど k 個」の連続区間に分け、(区間和)^2 の総和を最小化
      def solve(lam):
          # dp[i] = (先頭 i 個を分けたときの最小値, 区間数)
          dp = [(0, 0)] + [None] * n
          for i in range(1, n + 1):
              best = None
              for j in range(i):
                  c = dp[j][0] + (s[i] - s[j]) ** 2 + lam
                  cand = (c, dp[j][1] + 1)
                  if best is None or cand < best:
                      best = cand
              dp[i] = best
          return dp[n]
      ans = alien_dp(k, solve, 0, s[n] ** 2)
      （この内側の DP を CHT で O(n) にすれば全体 O(n log)）

    使用例:
    """
    # 個数は λ について広義単調減少。個数 <= k となる最小の λ を探す
    l = lo - 1
    r = hi
    while r - l > 1:
        mid = (l + r) >> 1
        if solve(mid)[1] <= k:
            r = mid
        else:
            l = mid
    # 同率の扱いによらず正しくなるよう、境界の両側で評価して良いほうを取る
    best = None
    for lam in (r - 1, r):
        if lam < lo or lam > hi:
            continue
        val = solve(lam)[0]
        if maximize:
            val += lam * k
            if best is None or val < best:
                best = val
        else:
            val -= lam * k
            if best is None or val > best:
                best = val
    return best
