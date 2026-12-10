from bisect import bisect_left

# 16 ビットの popcount 表
_POP = bytes(bin(i).count("1") for i in range(1 << 16))


class WaveletMatrix:
    """
    Wavelet Matrix  0-indexed・半開区間
    静的な配列（更新なし）に対して、区間の k 番目・値の範囲の個数や和を求める。
    構築 O(N log N)、クエリ O(log N)

    値は任意の整数でよい（内部で座標圧縮するので、負数や巨大な値もそのまま渡せる）。

    wm = WaveletMatrix(a)                  # 個数系のクエリのみ
    wm = WaveletMatrix(a, with_sum=True)   # 和のクエリも使う（メモリ・構築が約2倍）

    wm.access(i)                     # a[i]
    wm.rank(l, r, x)                 # a[l..r) に含まれる x の個数
    wm.kth_smallest(l, r, k)         # a[l..r) で k 番目(0-indexed)に小さい値
    wm.kth_largest(l, r, k)          # a[l..r) で k 番目(0-indexed)に大きい値
    wm.count_less(l, r, x)           # a[l..r) で x 未満の個数
    wm.range_freq(l, r, lo, hi)      # a[l..r) で lo <= v < hi の個数
    wm.prev_value(l, r, x)           # a[l..r) で x 未満の最大値（無ければ None）
    wm.next_value(l, r, x)           # a[l..r) で x 以上の最小値（無ければ None）
    --- with_sum=True のとき ---
    wm.sum_smallest(l, r, k)         # a[l..r) の小さい方から k 個の和
    wm.sum_largest(l, r, k)          # a[l..r) の大きい方から k 個の和
    wm.sum_less(l, r, x)             # a[l..r) で x 未満の値の和
    wm.range_sum(l, r, lo, hi)       # a[l..r) で lo <= v < hi の値の和

    実装メモ: クエリは if を使わずビット演算で左右を選んでいる。
      (p - q) >> 63 は p < q のとき -1（全ビット1）、そうでなければ 0 なので & で選択できる。
      PyPy ではデータ依存の分岐があると数倍遅くなるため。

    使用例:
    頂点 u の部分木のうち、深さ（根からの距離）が D の頂点の個数を答える
    Wavelet Matrixをオイラーツアー順に並べた深さ et.to_seq(et.depth) で構築し、rank(tin[u], tout[u], D)
    ABC202-E Count Descendants https://atcoder.jp/contests/abc202/submissions/81382755
    """

    def __init__(self, a, with_sum=False):
        n = len(a)
        self.n = n
        vals = sorted(set(a))
        self.vals = vals
        idx = {v: i for i, v in enumerate(vals)}
        log = max(1, (len(vals) - 1).bit_length())
        self.log = log
        self.with_sum = with_sum
        # 上位ビットから順に1段ずつ持つ。各段は 16 要素ごとのブロックに分け、
        #   t[2q]   = ブロック q より前にある「ビットが 0」の個数
        #   t[2q+1] = ブロック q の 16 要素ぶんのビット列（ビットが 0 の位置に 1 を立てる）
        # とする。「先頭 i 個のうちビットが 0 の個数」は
        #   t[2q] + _POP[t[2q+1] & ((1 << (i & 15)) - 1)]   (q = i >> 4)
        # で求まる。長さ N+1 の累積配列を持つより 16 倍小さく、キャッシュに乗るので数倍速い。
        nb = (n >> 4) + 1
        pop = _POP
        ts = []
        mids = []
        css = []
        cur = [idx[v] for v in a]     # 以降は圧縮後の値（vals の添字）で持つ
        for d in range(log - 1, -1, -1):
            t = [0] * (2 * nb)
            zero = []
            one = []
            for i in range(n):
                v = cur[i]
                if (v >> d) & 1:
                    one.append(v)
                else:
                    zero.append(v)
                    t[(i >> 4) << 1 | 1] |= 1 << (i & 15)
            c = 0
            for q in range(0, 2 * nb, 2):
                t[q] = c
                c += pop[t[q + 1]]
            ts.append(t)
            mids.append(c)
            cur = zero + one
            if with_sum:
                cs = [0] * (n + 1)
                sm = 0
                for i in range(n):
                    sm += vals[cur[i]]
                    cs[i + 1] = sm
                css.append(cs)
        self.ts = ts
        self.mids = mids
        self.css = css
        self.last = cur

    def access(self, i):
        ts = self.ts
        mids = self.mids
        pop = _POP
        for t in range(self.log):
            z = ts[t]
            q = i >> 4 << 1
            w = z[q + 1]
            zi = z[q] + pop[w & ((1 << (i & 15)) - 1)]
            if (w >> (i & 15)) & 1:
                i = zi
            else:
                i = mids[t] + i - zi
        return self.vals[self.last[i]]

    def kth_smallest(self, l, r, k):
        ts = self.ts
        pop = _POP
        mids = self.mids
        log = self.log
        res = 0
        for t in range(log):
            z = ts[t]
            q = l >> 4 << 1
            zl = z[q] + pop[z[q + 1] & ((1 << (l & 15)) - 1)]
            q = r >> 4 << 1
            zr = z[q] + pop[z[q + 1] & ((1 << (r & 15)) - 1)]
            c = zr - zl               # ビットが 0 の個数
            g = (k - c) >> 63         # k < c（0 の側へ進む）なら -1
            m = mids[t]
            l += m - zl               # まず 1 の側へ進んだことにして
            r += m - zr
            l += (zl - l) & g         # 0 の側なら (zl, zr) に置き換える
            r += (zr - r) & g
            k -= c & ~g
            res += res + 1 + g        # 1 の側へ進んだらビットを立てる
        return self.vals[res]

    def kth_largest(self, l, r, k):
        return self.kth_smallest(l, r, r - l - 1 - k)

    def count_less(self, l, r, x):
        x = bisect_left(self.vals, x)     # x 未満の値の種類数 = 圧縮後のしきい値
        if x <= 0:
            return 0
        log = self.log
        if x >= 1 << log:
            return r - l
        ts = self.ts
        pop = _POP
        mids = self.mids
        res = 0
        for t in range(log):
            z = ts[t]
            q = l >> 4 << 1
            zl = z[q] + pop[z[q + 1] & ((1 << (l & 15)) - 1)]
            q = r >> 4 << 1
            zr = z[q] + pop[z[q + 1] & ((1 << (r & 15)) - 1)]
            b = -((x >> (log - 1 - t)) & 1)   # x のビットが 1（1 の側へ進む）なら -1
            res += (zr - zl) & b              # そのとき 0 の側は丸ごと x 未満
            m = mids[t]
            l = zl + ((l + m - zl - zl) & b)
            r = zr + ((r + m - zr - zr) & b)
        return res

    def range_freq(self, l, r, lo, hi):
        if lo >= hi:
            return 0
        return self.count_less(l, r, hi) - self.count_less(l, r, lo)

    def rank(self, l, r, x):
        return self.count_less(l, r, x + 1) - self.count_less(l, r, x)

    def prev_value(self, l, r, x):
        c = self.count_less(l, r, x)
        return self.kth_smallest(l, r, c - 1) if c else None

    def next_value(self, l, r, x):
        c = self.count_less(l, r, x)
        return self.kth_smallest(l, r, c) if c < r - l else None

    def sum_smallest(self, l, r, k):
        if k <= 0:
            return 0
        if k > r - l:
            k = r - l
        ts = self.ts
        pop = _POP
        mids = self.mids
        css = self.css
        log = self.log
        res = 0
        val = 0
        for t in range(log):
            z = ts[t]
            cs = css[t]
            q = l >> 4 << 1
            zl = z[q] + pop[z[q + 1] & ((1 << (l & 15)) - 1)]
            q = r >> 4 << 1
            zr = z[q] + pop[z[q + 1] & ((1 << (r & 15)) - 1)]
            c = zr - zl
            g = (k - c) >> 63         # k < c（0 の側へ進む）なら -1
            # 1 の側へ進むとき、0 の側は丸ごと小さい方に含まれる
            res += (cs[zr] - cs[zl]) & ~g
            m = mids[t]
            l += m - zl
            r += m - zr
            l += (zl - l) & g
            r += (zr - r) & g
            k -= c & ~g
            val += val + 1 + g
        # 残りの k 個はすべて同じ値
        if k:
            res += self.vals[val] * k
        return res

    def sum_largest(self, l, r, k):
        if k > r - l:
            k = r - l
        return self.sum_smallest(l, r, r - l) - self.sum_smallest(l, r, r - l - k)

    def sum_less(self, l, r, x):
        x = bisect_left(self.vals, x)
        if x <= 0:
            return 0
        log = self.log
        if x >= 1 << log:
            return self.sum_smallest(l, r, r - l)
        ts = self.ts
        pop = _POP
        mids = self.mids
        css = self.css
        res = 0
        for t in range(log):
            z = ts[t]
            cs = css[t]
            q = l >> 4 << 1
            zl = z[q] + pop[z[q + 1] & ((1 << (l & 15)) - 1)]
            q = r >> 4 << 1
            zr = z[q] + pop[z[q + 1] & ((1 << (r & 15)) - 1)]
            b = -((x >> (log - 1 - t)) & 1)
            res += (cs[zr] - cs[zl]) & b
            m = mids[t]
            l = zl + ((l + m - zl - zl) & b)
            r = zr + ((r + m - zr - zr) & b)
        return res

    def range_sum(self, l, r, lo, hi):
        if lo >= hi:
            return 0
        return self.sum_less(l, r, hi) - self.sum_less(l, r, lo)
