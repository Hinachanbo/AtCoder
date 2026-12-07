class DequeSWAG:
    """
    両端 Sliding Window Aggregation（積を取れる両端キュー）
    両端への追加・両端からの削除・全体の積がならし O(1)。逆元が不要（min, gcd, 行列積など）。

    op: 二項演算（結合則を満たすこと。可換でなくてよい）
    e : 単位元
    dq = DequeSWAG(op, e)
    dq.append(x) / dq.appendleft(x)   # 右端 / 左端に追加
    dq.pop() / dq.popleft()           # 右端 / 左端を削除して返す
    dq.prod()                         # 左から順に op で畳み込んだ結果（空なら e）
    dq[i]                             # 左から i 番目（0-indexed）  O(1)
    len(dq)

    仕組み: 左側スタックと右側スタックに分けて持ち、片方が空になったら半分ずつに分け直す。

    使用例:
    """

    def __init__(self, op, e):
        self.op = op
        self.e = e
        # 左側スタック: 末尾が左端。fa[i] = op(fv[i], fv[i-1], ..., fv[0])
        self.fv = []
        self.fa = []
        # 右側スタック: 末尾が右端。ba[i] = op(bv[0], ..., bv[i])
        self.bv = []
        self.ba = []

    def __len__(self):
        return len(self.fv) + len(self.bv)

    def __getitem__(self, i):
        nf = len(self.fv)
        if i < 0:
            i += nf + len(self.bv)
        if i < nf:
            return self.fv[nf - 1 - i]
        return self.bv[i - nf]

    def appendleft(self, x):
        fa = self.fa
        self.fv.append(x)
        fa.append(self.op(x, fa[-1]) if fa else x)

    def append(self, x):
        ba = self.ba
        self.bv.append(x)
        ba.append(self.op(ba[-1], x) if ba else x)

    def _rebuild(self, items, k):
        # 左から順に並んだ items のうち、先頭 k 個を左側スタック、残りを右側スタックに入れ直す
        op = self.op
        fv = items[:k]
        fv.reverse()
        fa = fv[:]
        for i in range(1, len(fa)):
            fa[i] = op(fv[i], fa[i - 1])
        bv = items[k:]
        ba = bv[:]
        for i in range(1, len(ba)):
            ba[i] = op(ba[i - 1], bv[i])
        self.fv = fv
        self.fa = fa
        self.bv = bv
        self.ba = ba

    def popleft(self):
        if not self.fv:
            items = self.bv
            if not items:
                raise IndexError("pop from an empty DequeSWAG")
            self._rebuild(items, (len(items) + 1) >> 1)
        self.fa.pop()
        return self.fv.pop()

    def pop(self):
        if not self.bv:
            items = self.fv[::-1]
            if not items:
                raise IndexError("pop from an empty DequeSWAG")
            self._rebuild(items, len(items) >> 1)
        self.ba.pop()
        return self.bv.pop()

    def prod(self):
        fa = self.fa
        ba = self.ba
        if fa:
            if ba:
                return self.op(fa[-1], ba[-1])
            return fa[-1]
        if ba:
            return ba[-1]
        return self.e
