class ImplicitTreap:
    """
    暗黙キー Treap（列を管理する平衡二分木）  0-indexed・半開区間
    挿入・削除・区間反転・区間積・1点更新が期待 O(log N)
    配列ベース・非再帰（split / merge をループで書いている）

    注意: PyPy でも定数倍がかなり重い（1 操作あたりセグ木の 5〜10 倍程度）。
          N, Q が 2*10^5 級だと TLE しやすいので、反転や挿入が不要ならセグ木・BIT を使うこと。

    op: 二項演算（結合則。可換でなくてよい）、e: 単位元。区間積が不要なら省略できる。
    t = ImplicitTreap(op, e, 初期配列)   # O(N log N)
    t = ImplicitTreap(data=初期配列)     # 区間積なし（挿入・削除・反転・参照だけ）
    len(t)
    t.insert(k, x)        # 位置 k の直前に x を挿入（k = len なら末尾）
    t.append(x)
    t.erase(k)            # 位置 k の要素を削除して返す
    t.get(k) / t[k]       # 位置 k の要素
    t.set(k, x)           # 位置 k の要素を x に
    t.prod(l, r)          # op(a[l], ..., a[r-1])   l == r なら e
    t.all_prod()
    t.reverse(l, r)       # a[l..r) を反転
    t.rotate(l, m, r)     # a[l..r) を左回転して a[m] を先頭にする（[l,m) と [m,r) を入れ替える）
    t.to_list()           # 全要素のリスト  O(N)

    使用例:
    """

    def __init__(self, op=None, e=None, data=()):
        self.op = op
        self.e = e
        self.has_op = op is not None
        # 頂点 0 は番兵（空の木）
        self.lch = [0]
        self.rch = [0]
        self.pri = [0]
        self.val = [e]
        self.acc = [e]
        # racc: 逆順に掛けた積（反転したときに acc と入れ替える）
        self.racc = [e]
        self.sz = [0]
        self.rev = [False]
        self.free = []
        self.root = 0
        self._x = 88172645463325252
        for x in data:
            self.root = self._merge(self.root, self._new(x))

    def _rand(self):
        x = self._x
        x ^= (x << 13) & 0xFFFFFFFFFFFFFFFF
        x ^= x >> 7
        x ^= (x << 17) & 0xFFFFFFFFFFFFFFFF
        self._x = x
        return x

    def _new(self, x):
        if self.free:
            t = self.free.pop()
            self.lch[t] = 0
            self.rch[t] = 0
            self.pri[t] = self._rand()
            self.val[t] = x
            self.acc[t] = x
            self.racc[t] = x
            self.sz[t] = 1
            self.rev[t] = False
            return t
        self.lch.append(0)
        self.rch.append(0)
        self.pri.append(self._rand())
        self.val.append(x)
        self.acc.append(x)
        self.racc.append(x)
        self.sz.append(1)
        self.rev.append(False)
        return len(self.sz) - 1

    def _toggle(self, t):
        # 部分木 t を反転する（子への伝搬は遅延）
        self.lch[t], self.rch[t] = self.rch[t], self.lch[t]
        self.acc[t], self.racc[t] = self.racc[t], self.acc[t]
        self.rev[t] = not self.rev[t]

    def _push(self, t):
        if self.rev[t]:
            l = self.lch[t]
            r = self.rch[t]
            if l:
                self._toggle(l)
            if r:
                self._toggle(r)
            self.rev[t] = False

    def _update(self, t):
        l = self.lch[t]
        r = self.rch[t]
        self.sz[t] = self.sz[l] + self.sz[r] + 1
        if self.has_op:
            op = self.op
            v = self.val[t]
            acc = self.acc
            racc = self.racc
            a = v
            b = v
            if l:
                a = op(acc[l], a)
                b = op(b, racc[l])
            if r:
                a = op(a, acc[r])
                b = op(racc[r], b)
            acc[t] = a
            racc[t] = b

    def _merge(self, a, b):
        if not a:
            return b
        if not b:
            return a
        pri = self.pri
        lch = self.lch
        rch = self.rch
        push = self._push
        # 降りながら「どの頂点のどちら側に結果をつなぐか」を記録する（最下位ビット 1 = 左の子）
        path = []
        while a and b:
            if pri[a] > pri[b]:
                push(a)
                path.append(a << 1)
                a = rch[a]
            else:
                push(b)
                path.append(b << 1 | 1)
                b = lch[b]
        cur = a if a else b
        update = self._update
        while path:
            x = path.pop()
            t = x >> 1
            if x & 1:
                lch[t] = cur
            else:
                rch[t] = cur
            update(t)
            cur = t
        return cur

    def _split(self, t, k):
        # 先頭 k 個とそれ以降に分ける
        lch = self.lch
        rch = self.rch
        sz = self.sz
        push = self._push
        path = []
        while t:
            push(t)
            ls = sz[lch[t]]
            if k <= ls:
                path.append(t << 1 | 1)
                t = lch[t]
            else:
                k -= ls + 1
                path.append(t << 1)
                t = rch[t]
        l = r = 0
        update = self._update
        while path:
            x = path.pop()
            t = x >> 1
            if x & 1:
                lch[t] = r
                update(t)
                r = t
            else:
                rch[t] = l
                update(t)
                l = t
        return l, r

    def __len__(self):
        return self.sz[self.root]

    def insert(self, k, x):
        l, r = self._split(self.root, k)
        self.root = self._merge(self._merge(l, self._new(x)), r)

    def append(self, x):
        self.root = self._merge(self.root, self._new(x))

    def erase(self, k):
        l, r = self._split(self.root, k)
        m, r = self._split(r, 1)
        self.root = self._merge(l, r)
        self.free.append(m)
        return self.val[m]

    def get(self, k):
        lch = self.lch
        rch = self.rch
        sz = self.sz
        t = self.root
        while True:
            self._push(t)
            ls = sz[lch[t]]
            if k < ls:
                t = lch[t]
            elif k == ls:
                return self.val[t]
            else:
                k -= ls + 1
                t = rch[t]

    def __getitem__(self, k):
        return self.get(k)

    def set(self, k, x):
        l, r = self._split(self.root, k)
        m, r = self._split(r, 1)
        self.val[m] = x
        self.acc[m] = x
        self.racc[m] = x
        self.root = self._merge(self._merge(l, m), r)

    def prod(self, l, r):
        if l >= r:
            return self.e
        a, b = self._split(self.root, l)
        b, c = self._split(b, r - l)
        res = self.acc[b]
        self.root = self._merge(self._merge(a, b), c)
        return res

    def all_prod(self):
        return self.acc[self.root] if self.root else self.e

    def reverse(self, l, r):
        if r - l <= 1:
            return
        a, b = self._split(self.root, l)
        b, c = self._split(b, r - l)
        self._toggle(b)
        self.root = self._merge(self._merge(a, b), c)

    def rotate(self, l, m, r):
        if not l < m < r:
            return
        a, b = self._split(self.root, l)
        b, d = self._split(b, r - l)
        b, c = self._split(b, m - l)
        self.root = self._merge(self._merge(a, self._merge(c, b)), d)

    def to_list(self):
        lch = self.lch
        rch = self.rch
        val = self.val
        res = []
        st = []
        t = self.root
        while st or t:
            while t:
                self._push(t)
                st.append(t)
                t = lch[t]
            t = st.pop()
            res.append(val[t])
            t = rch[t]
        return res
