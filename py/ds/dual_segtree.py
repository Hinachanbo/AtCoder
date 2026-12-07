class DualSegTree:
    """
    双対セグメント木（非再帰）  0-indexed・半開区間
    区間作用・1点取得 O(log N)。遅延セグ木より軽い。

    composition(f, g): 「g を適用した後に f を適用する」作用  f∘g
    id_              : 恒等作用
    seg = DualSegTree(composition, id_, n)
    seg.apply(l, r, f)      # a[l..r) の各要素に f を作用
    seg.get(p)              # p にこれまで掛かった作用の合成（古い順に適用したもの）
    seg.set(p, f)           # p の作用を f に置き換える

    get が返すのは「作用の合成」なので、初期値 x への適用は自分で行う。
    作用が数値そのものなら（加算・chmin・代入など）そのまま値として使える。

    例:
      区間加算・1点取得      DualSegTree(lambda f, g: f + g, 0, n)          # 可換
      区間chmin・1点取得     DualSegTree(min, INF, n)                       # 可換
      区間代入・1点取得      DualSegTree(lambda f, g: g if f is None else f, None, n)
      区間に一次関数 ax+b    DualSegTree(lambda f, g: (f[0]*g[0] % M, (f[0]*g[1] + f[1]) % M), (1, 0), n)

    commutative=True を渡すと伝搬を省略して速くなる（作用が可換なときのみ）。

    使用例:
    """

    def __init__(self, composition, id_, n, commutative=False):
        self.composition = composition
        self.id = id_
        self.n = n
        log = max(1, (n - 1).bit_length())
        self.log = log
        self.size = 1 << log
        self.lz = [id_] * (2 * self.size)
        self.commutative = commutative

    def _push(self, k):
        lz = self.lz
        f = lz[k]
        if f == self.id:
            return
        composition = self.composition
        lz[2 * k] = composition(f, lz[2 * k])
        lz[2 * k + 1] = composition(f, lz[2 * k + 1])
        lz[k] = self.id

    def apply(self, l, r, f):
        if l >= r:
            return
        l += self.size
        r += self.size
        if not self.commutative:
            push = self._push
            for i in range(self.log, 0, -1):
                if ((l >> i) << i) != l:
                    push(l >> i)
                if ((r >> i) << i) != r:
                    push((r - 1) >> i)
        lz = self.lz
        composition = self.composition
        while l < r:
            if l & 1:
                lz[l] = composition(f, lz[l])
                l += 1
            if r & 1:
                r -= 1
                lz[r] = composition(f, lz[r])
            l >>= 1
            r >>= 1

    def get(self, p):
        p += self.size
        lz = self.lz
        composition = self.composition
        # 葉から根へ。上にあるものほど後から掛かった作用
        res = lz[p]
        p >>= 1
        while p:
            res = composition(lz[p], res)
            p >>= 1
        return res

    def set(self, p, f):
        p += self.size
        for i in range(self.log, 0, -1):
            self._push(p >> i)
        self.lz[p] = f
