from bisect import bisect_left


class ConvexHullTrick:
    """
    Convex Hull Trick（傾き単調版）
    直線 y = a*x + b の集合に対して、x での最小値（または最大値）を求める。
    追加 ならし O(1)、クエリ O(log N)

    追加する直線の傾きは単調であること（広義単調減少 か 広義単調増加 のどちらか。
    どちらの向きかは自動判定する）。クエリの x は任意の順でよい。
    傾きが単調でないときは下の LiChaoTree を使う。

    cht = ConvexHullTrick()                # 最小値クエリ
    cht = ConvexHullTrick(is_min=False)    # 最大値クエリ
    cht.add(a, b)                          # 直線 a*x + b を追加
    cht.query(x)                           # min(a*x + b)（直線が無いとエラー）

    すべて整数演算（誤差なし）。

    使用例:
    ConvexHullTrick
    EDPC - Z Frog 3: https://atcoder.jp/contests/dp/submissions/81370095
    ABC228-H Histogram : https://atcoder.jp/contests/abc228/submissions/81371296
    LiChaoTree
    ABC353 G - Merchant Takahashi https://atcoder.jp/contests/abc353/submissions/81371565
    """

    def __init__(self, is_min=True):
        self.sgn = 1 if is_min else -1
        # 内部では「最小値クエリ・傾き狭義単調減少」に正規化して持つ
        # dir = 1: そのまま / -1: x 軸を反転（傾きの符号を反転）して持つ / 0: 未確定
        self.dir = 0
        self.A = []
        self.B = []

    def __len__(self):
        return len(self.A)

    def add(self, a, b):
        if self.sgn < 0:
            a = -a
            b = -b
        A = self.A
        B = self.B
        if self.dir == 0:
            if not A:
                A.append(a)
                B.append(b)
                return
            if a == A[0]:
                if b < B[0]:
                    B[0] = b
                return
            if a < A[0]:
                self.dir = 1
            else:
                self.dir = -1
                A[0] = -A[0]
        if self.dir < 0:
            a = -a
        if a > A[-1]:
            raise ValueError("傾きが単調でない")
        if a == A[-1]:
            if b >= B[-1]:
                return
            A.pop()
            B.pop()
        # 末尾の直線 l2 が (l1, 新しい直線) に挟まれて不要なら取り除く
        while len(A) >= 2:
            a1 = A[-2]
            b1 = B[-2]
            a2 = A[-1]
            b2 = B[-1]
            if (b2 - b1) * (a2 - a) >= (b - b2) * (a1 - a2):
                A.pop()
                B.pop()
            else:
                break
        A.append(a)
        B.append(b)

    def query(self, x):
        A = self.A
        B = self.B
        if self.dir < 0:
            x = -x
        # f_i(x) <= f_{i+1}(x) となる最初の i が最適
        lo = 0
        hi = len(A) - 1
        while lo < hi:
            m = (lo + hi) >> 1
            if A[m] * x + B[m] <= A[m + 1] * x + B[m + 1]:
                hi = m
            else:
                lo = m + 1
        return (A[lo] * x + B[lo]) * self.sgn


class LiChaoTree:
    """
    Li Chao Tree
    直線・線分の追加と、x での最小値（または最大値）クエリ。傾きの順序は任意。
    直線追加 O(log N)、線分追加 O(log^2 N)、クエリ O(log N)

    クエリで使う x 座標をすべて先に渡す（先読み）。

    lct = LiChaoTree(xs)                   # xs: クエリする x 座標のリスト（重複・未ソート可）
    lct = LiChaoTree(xs, is_min=False)     # 最大値クエリ
    lct.add_line(a, b)                     # 直線 a*x + b
    lct.add_segment(a, b, l, r)            # l <= x < r の範囲だけ有効な a*x + b
    lct.query(x)                           # x は xs に含まれること。
                                           # 有効な直線が無ければ INF（最大値クエリなら -INF）

    使用例:
    """

    INF = 1 << 62

    def __init__(self, xs, is_min=True):
        self.sgn = 1 if is_min else -1
        xs = sorted(set(xs))
        n = len(xs)
        self.n = n
        log = max(1, (n - 1).bit_length())
        size = 1 << log
        self.log = log
        self.size = size
        self.idx = {x: i for i, x in enumerate(xs)}
        self.sorted_xs = xs
        # 2冪に揃えるため末尾は最後の座標で埋める
        self.xs = xs + [xs[-1] if n else 0] * (size - n)
        self.A = [0] * (2 * size)
        self.B = [self.INF] * (2 * size)

    def _add(self, k, a, b):
        A = self.A
        B = self.B
        xs = self.xs
        size = self.size
        d = k.bit_length() - 1
        w = size >> d
        l = (k - (1 << d)) * w
        r = l + w
        while True:
            m = (l + r) >> 1
            xl = xs[l]
            xm = xs[m]
            xr = xs[r - 1]
            ca = A[k]
            cb = B[k]
            left = a * xl + b < ca * xl + cb
            mid = a * xm + b < ca * xm + cb
            right = a * xr + b < ca * xr + cb
            if mid:
                A[k] = a
                B[k] = b
                a = ca
                b = cb
            if r - l == 1:
                return
            if left != mid:
                k = 2 * k
                r = m
            elif right != mid:
                k = 2 * k + 1
                l = m
            else:
                return

    def add_line(self, a, b):
        if self.sgn < 0:
            a = -a
            b = -b
        self._add(1, a, b)

    def add_segment(self, a, b, l, r):
        if self.sgn < 0:
            a = -a
            b = -b
        sx = self.sorted_xs
        l = bisect_left(sx, l) + self.size
        r = bisect_left(sx, r) + self.size
        while l < r:
            if l & 1:
                self._add(l, a, b)
                l += 1
            if r & 1:
                r -= 1
                self._add(r, a, b)
            l >>= 1
            r >>= 1

    def query(self, x):
        A = self.A
        B = self.B
        k = self.idx[x] + self.size
        res = self.INF
        while k:
            v = A[k] * x + B[k]
            if v < res:
                res = v
            k >>= 1
        return res * self.sgn
