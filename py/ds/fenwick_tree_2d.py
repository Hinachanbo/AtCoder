class FenwickTree2D:
    """
    2次元 Fenwick Tree (BIT)  0-indexed・半開区間
    点加算・長方形和 O(log H log W)。メモリ O(HW)

    bit = FenwickTree2D(h, w)
    bit.add(i, j, x)                 # a[i][j] += x
    bit.sum(i, j)                    # 0 <= i' < i, 0 <= j' < j の総和
    bit.range_sum(i1, j1, i2, j2)    # i1 <= i < i2, j1 <= j < j2 の総和
    bit.get(i, j)

    H, W が大きく点が疎なときは、座標圧縮するかオフラインで（1次元 BIT + 走査）処理する。

    使用例:
    """

    def __init__(self, h, w):
        self.h = h
        self.w = w
        self.w1 = w + 1
        self.t = [0] * ((h + 1) * (w + 1))

    def add(self, i, j, x):
        t = self.t
        h = self.h
        w = self.w
        w1 = self.w1
        i += 1
        j0 = j + 1
        while i <= h:
            base = i * w1
            j = j0
            while j <= w:
                t[base + j] += x
                j += j & -j
            i += i & -i

    def sum(self, i, j):
        t = self.t
        w1 = self.w1
        s = 0
        j0 = j
        while i > 0:
            base = i * w1
            j = j0
            while j > 0:
                s += t[base + j]
                j -= j & -j
            i -= i & -i
        return s

    def range_sum(self, i1, j1, i2, j2):
        return self.sum(i2, j2) - self.sum(i1, j2) - self.sum(i2, j1) + self.sum(i1, j1)

    def get(self, i, j):
        return self.range_sum(i, j, i + 1, j + 1)
