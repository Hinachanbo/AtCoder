class FenwickTree:
    """
    Fenwick Tree (BIT)  0-indexed・半開区間
    点加算・区間和 O(log N)

    bit = FenwickTree(n)          # または FenwickTree(n, 初期配列)  O(N)
    bit.add(i, x)                 # a[i] += x
    bit.sum(r)                    # a[0] + ... + a[r-1]
    bit.range_sum(l, r)           # a[l] + ... + a[r-1]
    bit.get(i)                    # a[i]
    bit.lower_bound(w)            # sum(i) >= w となる最小の i（無ければ n+1）
                                  # 各要素が非負のときのみ。「k番目(1-indexed)の要素の位置」は lower_bound(k) - 1

    使用例:
    """

    def __init__(self, n, data=None):
        self.n = n
        if data is None:
            self.t = [0] * (n + 1)
        else:
            t = [0] + list(data)
            for i in range(1, n + 1):
                j = i + (i & -i)
                if j <= n:
                    t[j] += t[i]
            self.t = t
        self.log = n.bit_length()

    def add(self, i, x):
        t = self.t
        n = self.n
        i += 1
        while i <= n:
            t[i] += x
            i += i & -i

    def sum(self, r):
        t = self.t
        s = 0
        while r > 0:
            s += t[r]
            r -= r & -r
        return s

    def range_sum(self, l, r):
        return self.sum(r) - self.sum(l)

    def get(self, i):
        return self.sum(i + 1) - self.sum(i)

    def lower_bound(self, w):
        if w <= 0:
            return 0
        t = self.t
        n = self.n
        i = 0
        k = 1 << self.log
        while k:
            if i + k <= n and t[i + k] < w:
                w -= t[i + k]
                i += k
            k >>= 1
        return i + 1


class RangeAddFenwickTree:
    """
    区間加算・区間和の BIT  0-indexed・半開区間  各 O(log N)

    bit = RangeAddFenwickTree(n)
    bit.add(l, r, x)        # a[l..r) += x
    bit.sum(r)              # a[0] + ... + a[r-1]
    bit.range_sum(l, r)
    """

    def __init__(self, n):
        self.n = n
        self.t0 = [0] * (n + 2)
        self.t1 = [0] * (n + 2)

    def _add(self, t, i, x):
        n = self.n + 1
        i += 1
        while i <= n:
            t[i] += x
            i += i & -i

    def add(self, l, r, x):
        self._add(self.t0, l, -x * l)
        self._add(self.t0, r, x * r)
        self._add(self.t1, l, x)
        self._add(self.t1, r, -x)

    def sum(self, r):
        t0 = self.t0
        t1 = self.t1
        s0 = s1 = 0
        i = r
        while i > 0:
            s0 += t0[i]
            s1 += t1[i]
            i -= i & -i
        return s0 + s1 * r

    def range_sum(self, l, r):
        return self.sum(r) - self.sum(l)


def inversion_number(a):
    """
    転倒数（i < j かつ a[i] > a[j] の組の個数） O(N log N)
    値は任意の比較可能なもの（内部で座標圧縮する）
    """
    vals = sorted(set(a))
    idx = {v: i + 1 for i, v in enumerate(vals)}
    m = len(vals)
    t = [0] * (m + 1)
    res = 0
    for k, v in enumerate(a):
        i = idx[v]
        # これまでに出た v 以下の個数
        s = 0
        j = i
        while j > 0:
            s += t[j]
            j -= j & -j
        res += k - s
        while i <= m:
            t[i] += 1
            i += i & -i
    return res
