class DynamicSegTree:
    """
    動的セグメント木（必要なノードだけ作る）  0-indexed・半開区間
    添字の範囲が 10**18 などと大きいときに座標圧縮なしで使える。
    1点更新・区間積 O(log N)。メモリは set 1回あたり O(log N) ノード。

    seg = DynamicSegTree(op, e, n)   # 添字は [0, n)。全要素 e
    seg.set(p, x)                    # a[p] = x
    seg.get(p)                       # a[p]
    seg.prod(l, r)                   # op(a[l], ..., a[r-1])
    seg.all_prod()
    seg.max_right(l, f)              # f(op(a[l..r))) が True となる最大の r
    seg.min_left(r, f)               # f(op(a[l..r))) が True となる最小の l
                                     # f は単調で f(e) == True であること

    注意: クエリが先読みできるなら、座標圧縮 + 通常のセグ木のほうが速い。

    使用例:
    """

    def __init__(self, op, e, n):
        self.op = op
        self.e = e
        self.n = n
        self.log = max(1, (n - 1).bit_length())
        self.size = 1 << self.log
        # ノード 0 は「存在しない」を表す番兵（値 e）、ノード 1 が根
        self.lc = [0, 0]
        self.rc = [0, 0]
        self.d = [e, e]

    def set(self, p, x):
        lc = self.lc
        rc = self.rc
        d = self.d
        e = self.e
        k = 1
        path = []
        for i in range(self.log - 1, -1, -1):
            path.append(k)
            if (p >> i) & 1:
                c = rc[k]
                if not c:
                    c = rc[k] = len(d)
                    lc.append(0)
                    rc.append(0)
                    d.append(e)
            else:
                c = lc[k]
                if not c:
                    c = lc[k] = len(d)
                    lc.append(0)
                    rc.append(0)
                    d.append(e)
            k = c
        d[k] = x
        op = self.op
        for k in reversed(path):
            d[k] = op(d[lc[k]], d[rc[k]])

    def get(self, p):
        lc = self.lc
        rc = self.rc
        k = 1
        for i in range(self.log - 1, -1, -1):
            k = rc[k] if (p >> i) & 1 else lc[k]
            if not k:
                return self.e
        return self.d[k]

    def prod(self, l, r):
        res = self.e
        if l >= r:
            return res
        lc = self.lc
        rc = self.rc
        d = self.d
        op = self.op
        # (ノード, 区間左端, 区間右端) を左から順にたどる
        sk = [1]
        sa = [0]
        sb = [self.size]
        while sk:
            k = sk.pop()
            a = sa.pop()
            b = sb.pop()
            if not k or b <= l or r <= a:
                continue
            if l <= a and b <= r:
                res = op(res, d[k])
                continue
            m = (a + b) >> 1
            sk.append(rc[k])
            sa.append(m)
            sb.append(b)
            sk.append(lc[k])
            sa.append(a)
            sb.append(m)
        return res

    def all_prod(self):
        return self.d[1]

    def max_right(self, l, f):
        if l >= self.n:
            return self.n
        lc = self.lc
        rc = self.rc
        d = self.d
        op = self.op
        sm = self.e
        sk = [1]
        sa = [0]
        sb = [self.size]
        while sk:
            k = sk.pop()
            a = sa.pop()
            b = sb.pop()
            # 存在しないノードは全要素 e なので sm は変わらない
            if not k or b <= l:
                continue
            if l <= a:
                t = op(sm, d[k])
                if f(t):
                    sm = t
                    continue
                if b - a == 1:
                    return min(a, self.n)
            m = (a + b) >> 1
            sk.append(rc[k])
            sa.append(m)
            sb.append(b)
            sk.append(lc[k])
            sa.append(a)
            sb.append(m)
        return self.n

    def min_left(self, r, f):
        if r <= 0:
            return 0
        lc = self.lc
        rc = self.rc
        d = self.d
        op = self.op
        sm = self.e
        sk = [1]
        sa = [0]
        sb = [self.size]
        while sk:
            k = sk.pop()
            a = sa.pop()
            b = sb.pop()
            if not k or r <= a:
                continue
            if b <= r:
                t = op(d[k], sm)
                if f(t):
                    sm = t
                    continue
                if b - a == 1:
                    return b
            m = (a + b) >> 1
            sk.append(lc[k])
            sa.append(a)
            sb.append(m)
            sk.append(rc[k])
            sa.append(m)
            sb.append(b)
        return 0
