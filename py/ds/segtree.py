class SegTree:
    """
    セグメント木（非再帰）  0-indexed・半開区間
    1点更新・区間積 O(log N)

    op: 二項演算（結合則を満たすこと。可換でなくてよい）
    e : 単位元
    seg = SegTree(op, e, n)        # 長さ n、全要素 e
    seg = SegTree(op, e, 配列)     # 配列で初期化  O(N)
    seg.set(p, x)                  # a[p] = x
    seg.get(p)                     # a[p]
    seg.prod(l, r)                 # op(a[l], ..., a[r-1])   l == r なら e
    seg.all_prod()
    seg.max_right(l, f)            # f(op(a[l..r))) が True となる最大の r
    seg.min_left(r, f)             # f(op(a[l..r))) が True となる最小の l
                                   # f は単調で f(e) == True であること

    例:
      区間最小  SegTree(min, 10**18, n)
      区間和    SegTree(lambda a, b: a + b, 0, n)   （operator.add でも可）
      区間gcd   SegTree(math.gcd, 0, n)

    使用例:
    区間max
    ABC353 G - Merchant Takahashi https://atcoder.jp/contests/abc353/submissions/81371565
    """

    def __init__(self, op, e, v):
        if isinstance(v, int):
            v = [e] * v
        n = len(v)
        self.op = op
        self.e = e
        self.n = n
        log = max(1, (n - 1).bit_length())
        size = 1 << log
        self.log = log
        self.size = size
        d = [e] * (2 * size)
        d[size:size + n] = v
        for i in range(size - 1, 0, -1):
            d[i] = op(d[2 * i], d[2 * i + 1])
        self.d = d

    def set(self, p, x):
        d = self.d
        op = self.op
        p += self.size
        d[p] = x
        p >>= 1
        while p:
            d[p] = op(d[2 * p], d[2 * p + 1])
            p >>= 1

    def get(self, p):
        return self.d[p + self.size]

    def prod(self, l, r):
        d = self.d
        op = self.op
        sml = smr = self.e
        l += self.size
        r += self.size
        while l < r:
            if l & 1:
                sml = op(sml, d[l])
                l += 1
            if r & 1:
                r -= 1
                smr = op(d[r], smr)
            l >>= 1
            r >>= 1
        return op(sml, smr)

    def all_prod(self):
        return self.d[1]

    def max_right(self, l, f):
        if l == self.n:
            return self.n
        d = self.d
        op = self.op
        size = self.size
        l += size
        sm = self.e
        while True:
            while l % 2 == 0:
                l >>= 1
            if not f(op(sm, d[l])):
                while l < size:
                    l *= 2
                    if f(op(sm, d[l])):
                        sm = op(sm, d[l])
                        l += 1
                return l - size
            sm = op(sm, d[l])
            l += 1
            if l & -l == l:
                break
        return self.n

    def min_left(self, r, f):
        if r == 0:
            return 0
        d = self.d
        op = self.op
        size = self.size
        r += size
        sm = self.e
        while True:
            r -= 1
            while r > 1 and r % 2:
                r >>= 1
            if not f(op(d[r], sm)):
                while r < size:
                    r = 2 * r + 1
                    if f(op(d[r], sm)):
                        sm = op(d[r], sm)
                        r -= 1
                return r + 1 - size
            sm = op(d[r], sm)
            if r & -r == r:
                break
        return 0
