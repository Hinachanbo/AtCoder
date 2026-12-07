def parallel_binary_search(q, m, init, apply, check):
    """
    並列二分探索の雛形
    「操作を 0, 1, ..., m-1 の順に適用していく。質問 i の条件が初めて成り立つのは何個適用した後か」
    を、全質問まとめて O((m + q) log m) 回の apply / check で求める。

    q     : 質問の個数
    m     : 操作の個数
    init(): データ構造を「何も適用していない状態」に戻す
    apply(t): t 番目（0-indexed）の操作を適用する
    check(i): 今の状態で質問 i の条件が成り立つか（bool）
              操作を進めると False → True に1回だけ変わる（単調）こと

    戻り値: ans[i] = 条件が成り立つ最小の適用個数 t（0 <= t <= m）。
            m 個すべて適用しても成り立たないなら m + 1。

    init は約 log2(m) + 2 回、apply は各回 m 回まで、check は各回 q 回呼ばれる。

    例: 辺を順に追加していき、a[i] と b[i] が初めて連結になるのは何本目の後か
      uf = None
      def init():
          nonlocal uf
          uf = UnionFind(n)
      def apply(t):
          uf.merge(*edges[t])
      def check(i):
          return uf.same(a[i], b[i])
      ans = parallel_binary_search(q, m, init, apply, check)

    使用例:
    """
    # lo[i]: 成り立たないと分かっている個数（-1 は番兵）  hi[i]: 成り立つと分かっている個数（m+1 は番兵）
    lo = [-1] * q
    hi = [m + 1] * q
    while True:
        bucket = [[] for _ in range(m + 1)]
        rest = False
        for i in range(q):
            if hi[i] - lo[i] > 1:
                bucket[(lo[i] + hi[i]) >> 1].append(i)
                rest = True
        if not rest:
            break
        init()
        for t in range(m + 1):
            # ここでは操作を t 個適用した状態
            for i in bucket[t]:
                if check(i):
                    hi[i] = t
                else:
                    lo[i] = t
            if t < m:
                apply(t)
    return hi
