class SqrtDecomposition:
    """
    平方分割（雛形）  0-indexed・半開区間
    配列を幅 √N のブロックに分け、ブロックごとの積を持つ。
    1点更新 O(1)（inv が無いときは O(√N)）、区間積 O(√N)

    セグ木で書けるものはセグ木のほうが速い。これは「ブロックごとにソート列を持つ」
    「ブロックごとに遅延値を持つ」など、セグ木に載らない処理に書き換えるための土台。

    op: 二項演算（結合則）  e: 単位元
    inv: 逆元を返す関数（op が可換群のとき。指定すると set が O(1) になる）

    sd = SqrtDecomposition(op, e, n または 配列)
    sd = SqrtDecomposition(op, e, a, inv=lambda x: -x)
    sd.set(k, x)          # a[k] = x
    sd.add(k, x)          # a[k] = op(a[k], x)   （op が可換のとき）
    sd.get(k)
    sd.prod(l, r)         # op(a[l], ..., a[r-1])

    使用例:
    """

    def __init__(self, op, e, v, inv=None, b=None):
        if isinstance(v, int):
            v = [e] * v
        n = len(v)
        self.op = op
        self.e = e
        self.inv = inv
        self.n = n
        if b is None:
            b = max(1, int(n ** 0.5))
        self.b = b
        self.dat = list(v)
        self.block = [e] * ((n + b - 1) // b)
        for i in range(len(self.block)):
            self._rebuild(i)

    def _rebuild(self, i):
        # ブロック i の積を作り直す
        op = self.op
        dat = self.dat
        s = self.e
        for j in range(i * self.b, min(self.n, (i + 1) * self.b)):
            s = op(s, dat[j])
        self.block[i] = s

    def set(self, k, x):
        i = k // self.b
        if self.inv is None:
            self.dat[k] = x
            self._rebuild(i)
        else:
            op = self.op
            self.block[i] = op(op(self.block[i], self.inv(self.dat[k])), x)
            self.dat[k] = x

    def add(self, k, x):
        i = k // self.b
        self.block[i] = self.op(self.block[i], x)
        self.dat[k] = self.op(self.dat[k], x)

    def get(self, k):
        return self.dat[k]

    def prod(self, l, r):
        op = self.op
        dat = self.dat
        b = self.b
        res = self.e
        lb = l // b
        rb = r // b
        if lb == rb:
            for i in range(l, r):
                res = op(res, dat[i])
            return res
        # 左の端数 → 中のブロック → 右の端数
        for i in range(l, (lb + 1) * b):
            res = op(res, dat[i])
        block = self.block
        for i in range(lb + 1, rb):
            res = op(res, block[i])
        for i in range(rb * b, r):
            res = op(res, dat[i])
        return res
