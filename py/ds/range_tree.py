from bisect import bisect_left


class RangeTree:
    """
    領域木（BIT on BIT）
    加算する可能性のある点を先にすべて登録しておくと、点加算・矩形和をオンラインで処理できる。
    座標は任意の整数。矩形は半開区間 [xl, xr) × [yl, yr)
    構築 O(N log N)、加算・矩形和 O(log^2 N)、メモリ O(N log N)

    rt = RangeTree()
    rt.add_point(x, y)            # 後で加算する可能性のある点を登録（重複して登録してよい）
    rt.build()                    # 登録が終わったら 1 回呼ぶ
    rt.add(x, y, w)               # 点 (x, y) に w を加算（登録済みの点であること）
    rt.sum(xl, yl, xr, yr)        # 矩形内の総和
    rt.prefix_sum(x, y)           # X < x かつ Y < y の総和

    クエリを先読みできるなら ds/offline_rectangle.py の方が軽い。
    目安（PyPy 3.11）: 点 2*10^5・加算 2*10^5 回・矩形和 2*10^5 回で 9 秒程度かかる。
                       合計 10^5 回程度までが実用範囲。

    使用例:
    """

    def __init__(self):
        self.pts = []

    def add_point(self, x, y):
        self.pts.append((x, y))

    def build(self):
        pts = self.pts
        xs = sorted(set(p[0] for p in pts))
        n = len(xs)
        self.xs = xs
        self.n = n
        xi = {x: i + 1 for i, x in enumerate(xs)}
        self.xi = xi
        # 外側 BIT の各ノードが担当する点の y 座標（昇順・重複なし）
        ys = [[] for _ in range(n + 1)]
        for x, y in sorted(set(pts), key=lambda p: p[1]):
            i = xi[x]
            while i <= n:
                yi = ys[i]
                if not yi or yi[-1] != y:
                    yi.append(y)
                i += i & -i
        self.ys = ys
        # 内側 BIT（1-indexed）
        self.bit = [[0] * (len(yi) + 1) for yi in ys]

    def add(self, x, y, w):
        n = self.n
        ys = self.ys
        bit = self.bit
        i = self.xi[x]
        while i <= n:
            yi = ys[i]
            b = bit[i]
            m = len(yi)
            j = bisect_left(yi, y) + 1
            while j <= m:
                b[j] += w
                j += j & -j
            i += i & -i

    def prefix_sum(self, x, y):
        ys = self.ys
        bit = self.bit
        i = bisect_left(self.xs, x)
        s = 0
        while i > 0:
            b = bit[i]
            j = bisect_left(ys[i], y)
            while j > 0:
                s += b[j]
                j -= j & -j
            i -= i & -i
        return s

    def sum(self, xl, yl, xr, yr):
        ys = self.ys
        bit = self.bit
        xs = self.xs
        s = 0
        i = bisect_left(xs, xr)
        while i > 0:
            b = bit[i]
            yi = ys[i]
            j = bisect_left(yi, yr)
            while j > 0:
                s += b[j]
                j -= j & -j
            j = bisect_left(yi, yl)
            while j > 0:
                s -= b[j]
                j -= j & -j
            i -= i & -i
        i = bisect_left(xs, xl)
        while i > 0:
            b = bit[i]
            yi = ys[i]
            j = bisect_left(yi, yr)
            while j > 0:
                s -= b[j]
                j -= j & -j
            j = bisect_left(yi, yl)
            while j > 0:
                s += b[j]
                j -= j & -j
            i -= i & -i
        return s
