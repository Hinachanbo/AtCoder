class PersistentSegTree:
    """
    永続セグメント木  0-indexed・半開区間
    過去のすべてのバージョンに対して区間積を取れる。
    1点更新（新バージョン作成）・区間積 O(log N)。メモリは更新1回あたり O(log N) ノード。

    バージョンは「根のノード番号」（整数）で表す。

    seg = PersistentSegTree(op, e, n または 配列)
    r0 = seg.root                     # 初期バージョン
    r1 = seg.set(r0, p, x)            # r0 の a[p] を x にした新バージョン（r0 はそのまま残る）
    seg.get(r, p)                     # バージョン r の a[p]
    seg.prod(r, l, r_)                # バージョン r の op(a[l], ..., a[r_-1])
    seg.all_prod(r)

    典型: 「i 番目まで挿入した時点の木」を roots[i] に持っておき、
          区間 [l, r) の情報を roots[r] と roots[l] の差分で求める（区間 k 番目など）。

    使用例:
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
        # 初期の完全二分木はヒープ順（ノード k の子は 2k, 2k+1）で作る。ノード 0 は未使用
        d = [e] * (2 * size)
        d[size:size + n] = v
        for i in range(size - 1, 0, -1):
            d[i] = op(d[2 * i], d[2 * i + 1])
        lc = [0] * (2 * size)
        rc = [0] * (2 * size)
        for i in range(1, size):
            lc[i] = 2 * i
            rc[i] = 2 * i + 1
        self.d = d
        self.lc = lc
        self.rc = rc
        self.root = 1

    def set(self, root, p, x):
        lc = self.lc
        rc = self.rc
        d = self.d
        op = self.op
        log = self.log
        path = []
        k = root
        for i in range(log - 1, -1, -1):
            path.append(k)
            k = rc[k] if (p >> i) & 1 else lc[k]
        new = len(d)
        d.append(x)
        lc.append(0)
        rc.append(0)
        for i in range(log):
            par = path[log - 1 - i]
            if (p >> i) & 1:
                l = lc[par]
                r = new
            else:
                l = new
                r = rc[par]
            new = len(d)
            d.append(op(d[l], d[r]))
            lc.append(l)
            rc.append(r)
        return new

    def get(self, root, p):
        lc = self.lc
        rc = self.rc
        k = root
        for i in range(self.log - 1, -1, -1):
            k = rc[k] if (p >> i) & 1 else lc[k]
        return self.d[k]

    def prod(self, root, l, r):
        res = self.e
        if l >= r:
            return res
        lc = self.lc
        rc = self.rc
        d = self.d
        op = self.op
        sk = [root]
        sa = [0]
        sb = [self.size]
        while sk:
            k = sk.pop()
            a = sa.pop()
            b = sb.pop()
            if b <= l or r <= a:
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

    def all_prod(self, root):
        return self.d[root]
