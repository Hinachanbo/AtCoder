class LazySegTree:
    """
    遅延評価セグメント木（非再帰）  0-indexed・半開区間
    区間作用・区間積 O(log N)

    op(a, b)        : 値どうしの二項演算
    e               : op の単位元
    mapping(f, x)   : 値 x に作用 f を適用した結果
    composition(f, g): 「g を適用した後に f を適用する」作用  f∘g
    id_             : 恒等作用

    seg = LazySegTree(op, e, mapping, composition, id_, n または 配列)
    seg.set(p, x) / seg.get(p)
    seg.prod(l, r) / seg.all_prod()
    seg.apply(l, r, f)       # a[l..r) の各要素に f を作用
    seg.apply_point(p, f)
    seg.max_right(l, g) / seg.min_left(r, g)

    注意: 区間和に区間加算する場合など、作用が区間長に依存するときは
          値を (和, 長さ) の組で持つ（下の例を参照）。

    例1: 区間加算・区間最小
      LazySegTree(min, INF, lambda f, x: f + x, lambda f, g: f + g, 0, a)
    例2: 区間加算・区間和（値 = 和 << 32 | 長さ のように1整数に詰めると PyPy で速い）
      MASK = (1 << 32) - 1
      op = lambda a, b: a + b
      mapping = lambda f, x: x + ((f * (x & MASK)) << 32)
      seg = LazySegTree(op, 0, mapping, lambda f, g: f + g, 0, [(v << 32) | 1 for v in a])
      seg.prod(l, r) >> 32
    例3: 区間更新（代入）・区間最小   id_ には値として現れないもの（None など）を使う
      mapping = lambda f, x: x if f is None else f
      composition = lambda f, g: g if f is None else f

    「区間加算・区間最小/最大」「区間アフィン・区間和(mod)」は、このファイルの下にある
    特化版 RangeAddRangeMin / RangeAffineRangeSum を使うと関数を書かずに済む。

    使用例:
    区間アフィン変換
    ABC332-F Random Update Query https://atcoder.jp/contests/abc332/submissions/81417155
    """

    def __init__(self, op, e, mapping, composition, id_, v):
        if isinstance(v, int):
            v = [e] * v
        n = len(v)
        self.op = op
        self.e = e
        self.mapping = mapping
        self.composition = composition
        self.id = id_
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
        self.lz = [id_] * size

    def _all_apply(self, k, f):
        self.d[k] = self.mapping(f, self.d[k])
        if k < self.size:
            self.lz[k] = self.composition(f, self.lz[k])

    def _push(self, k):
        lz = self.lz
        f = lz[k]
        if f == self.id:
            return
        d = self.d
        mapping = self.mapping
        size = self.size
        c = 2 * k
        d[c] = mapping(f, d[c])
        d[c + 1] = mapping(f, d[c + 1])
        if c < size:
            composition = self.composition
            lz[c] = composition(f, lz[c])
            lz[c + 1] = composition(f, lz[c + 1])
        lz[k] = self.id

    def _update(self, k):
        self.d[k] = self.op(self.d[2 * k], self.d[2 * k + 1])

    def set(self, p, x):
        p += self.size
        for i in range(self.log, 0, -1):
            self._push(p >> i)
        self.d[p] = x
        for i in range(1, self.log + 1):
            self._update(p >> i)

    def get(self, p):
        p += self.size
        for i in range(self.log, 0, -1):
            self._push(p >> i)
        return self.d[p]

    def prod(self, l, r):
        if l == r:
            return self.e
        l += self.size
        r += self.size
        push = self._push
        for i in range(self.log, 0, -1):
            if ((l >> i) << i) != l:
                push(l >> i)
            if ((r >> i) << i) != r:
                push((r - 1) >> i)
        d = self.d
        op = self.op
        sml = smr = self.e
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

    def apply_point(self, p, f):
        p += self.size
        for i in range(self.log, 0, -1):
            self._push(p >> i)
        self.d[p] = self.mapping(f, self.d[p])
        for i in range(1, self.log + 1):
            self._update(p >> i)

    def apply(self, l, r, f):
        if l == r:
            return
        l += self.size
        r += self.size
        push = self._push
        log = self.log
        for i in range(log, 0, -1):
            if ((l >> i) << i) != l:
                push(l >> i)
            if ((r >> i) << i) != r:
                push((r - 1) >> i)
        l2, r2 = l, r
        all_apply = self._all_apply
        while l < r:
            if l & 1:
                all_apply(l, f)
                l += 1
            if r & 1:
                r -= 1
                all_apply(r, f)
            l >>= 1
            r >>= 1
        l, r = l2, r2
        update = self._update
        for i in range(1, log + 1):
            if ((l >> i) << i) != l:
                update(l >> i)
            if ((r >> i) << i) != r:
                update((r - 1) >> i)

    def max_right(self, l, g):
        if l == self.n:
            return self.n
        size = self.size
        l += size
        for i in range(self.log, 0, -1):
            self._push(l >> i)
        d = self.d
        op = self.op
        sm = self.e
        while True:
            while l % 2 == 0:
                l >>= 1
            if not g(op(sm, d[l])):
                while l < size:
                    self._push(l)
                    l *= 2
                    if g(op(sm, d[l])):
                        sm = op(sm, d[l])
                        l += 1
                return l - size
            sm = op(sm, d[l])
            l += 1
            if l & -l == l:
                break
        return self.n

    def min_left(self, r, g):
        if r == 0:
            return 0
        size = self.size
        r += size
        for i in range(self.log, 0, -1):
            self._push((r - 1) >> i)
        d = self.d
        op = self.op
        sm = self.e
        while True:
            r -= 1
            while r > 1 and r % 2:
                r >>= 1
            if not g(op(d[r], sm)):
                while r < size:
                    self._push(r)
                    r = 2 * r + 1
                    if g(op(d[r], sm)):
                        sm = op(d[r], sm)
                        r -= 1
                return r + 1 - size
            sm = op(d[r], sm)
            if r & -r == r:
                break
        return 0


# ---------------------------------------------------------------------------
# 以下は頻出パターンの特化版（演算を直接書いてあるので、関数や値の詰め方を考えずに使える）。
#   RangeAddRangeMin    : 区間加算・区間最小（is_max=True で区間最大）
#   RangeAffineRangeSum : 区間アフィン変換 x → b*x + c・区間和（mod）
#                         （区間加算は b=1、区間代入は b=0、区間定数倍は c=0）
# 速度の目安（PyPy 3.11、N = Q = 2e5、区間作用と区間積を各 2e5 回）:
#   区間加算・区間最小      汎用 LazySegTree 約 0.75 秒 / RangeAddRangeMin 約 0.65 秒
#   区間アフィン・区間和    汎用でタプル (和, 長さ) を使うと約 2.7 秒
#                           汎用で 1 整数に詰めると約 1.1 秒 / RangeAffineRangeSum 約 1.1 秒
# 実装メモ: push のループを別メソッドに切り出すと PyPy では 2 倍以上遅くなるので、
#           apply / prod の中に直接書いている。
# どちらも max_right / min_left は無い（セグ木上の二分探索が必要なら LazySegTree を使う）。
# ---------------------------------------------------------------------------


class RangeAddRangeMin:
    """
    区間加算・区間最小（または区間最大）の遅延セグ木  0-indexed・半開区間  各 O(log N)

    seg = RangeAddRangeMin(n または 配列)            # n を渡すと全要素 0
    seg = RangeAddRangeMin(配列, is_max=True)        # 区間最大にする
    seg.apply(l, r, x)       # a[l..r) += x
    seg.prod(l, r)           # min(a[l..r))（is_max なら max）。空区間は INF（is_max なら -INF）
    seg.all_prod()
    seg.get(p) / seg.set(p, x)

    使用例:
    """

    INF = 1 << 60

    def __init__(self, v, is_max=False):
        if isinstance(v, int):
            v = [0] * v
        n = len(v)
        self.n = n
        self.sign = sign = -1 if is_max else 1      # 最大のときは符号を反転して最小として持つ
        log = max(1, (n - 1).bit_length())
        size = 1 << log
        self.log = log
        self.size = size
        d = [self.INF] * (2 * size)
        for i in range(n):
            d[size + i] = v[i] * sign
        for i in range(size - 1, 0, -1):
            x = d[2 * i]
            y = d[2 * i + 1]
            d[i] = x if x < y else y
        self.d = d
        self.lz = [0] * (2 * size)

    def _push(self, k):
        lz = self.lz
        f = lz[k]
        if f:
            d = self.d
            c = 2 * k
            d[c] += f
            d[c + 1] += f
            lz[c] += f
            lz[c + 1] += f
            lz[k] = 0

    def _push_range(self, l, r):
        # [l, r)（size 加算済み）の境界にかかる祖先の遅延を上から下ろす
        push = self._push
        for i in range(self.log, 0, -1):
            if ((l >> i) << i) != l:
                push(l >> i)
            if ((r >> i) << i) != r:
                push((r - 1) >> i)

    def apply(self, l, r, x):
        if l >= r:
            return
        x *= self.sign
        l += self.size
        r += self.size
        push = self._push
        for i in range(self.log, 0, -1):
            if ((l >> i) << i) != l:
                push(l >> i)
            if ((r >> i) << i) != r:
                push((r - 1) >> i)
        d = self.d
        lz = self.lz
        l2 = l
        r2 = r
        while l < r:
            if l & 1:
                d[l] += x
                lz[l] += x
                l += 1
            if r & 1:
                r -= 1
                d[r] += x
                lz[r] += x
            l >>= 1
            r >>= 1
        l = l2
        r = r2
        for i in range(1, self.log + 1):
            if ((l >> i) << i) != l:
                k = l >> i
                x = d[2 * k]
                y = d[2 * k + 1]
                d[k] = x if x < y else y
            if ((r >> i) << i) != r:
                k = (r - 1) >> i
                x = d[2 * k]
                y = d[2 * k + 1]
                d[k] = x if x < y else y

    def prod(self, l, r):
        res = self.INF
        if l < r:
            l += self.size
            r += self.size
            push = self._push
            for i in range(self.log, 0, -1):
                if ((l >> i) << i) != l:
                    push(l >> i)
                if ((r >> i) << i) != r:
                    push((r - 1) >> i)
            d = self.d
            while l < r:
                if l & 1:
                    if d[l] < res:
                        res = d[l]
                    l += 1
                if r & 1:
                    r -= 1
                    if d[r] < res:
                        res = d[r]
                l >>= 1
                r >>= 1
        return res * self.sign

    def all_prod(self):
        return self.d[1] * self.sign

    def get(self, p):
        p += self.size
        self._push_range(p, p + 1)
        return self.d[p] * self.sign

    def set(self, p, x):
        p += self.size
        self._push_range(p, p + 1)
        d = self.d
        d[p] = x * self.sign
        p >>= 1
        while p:
            x = d[2 * p]
            y = d[2 * p + 1]
            d[p] = x if x < y else y
            p >>= 1


class RangeAffineRangeSum:
    """
    区間アフィン変換・区間和（mod）の遅延セグ木  0-indexed・半開区間  各 O(log N)

    seg = RangeAffineRangeSum(n または 配列, mod=998244353)   # n を渡すと全要素 0
    seg.apply(l, r, b, c)    # a[i] = b * a[i] + c  (l <= i < r)
                             #   区間加算: apply(l, r, 1, x)   区間代入: apply(l, r, 0, x)
                             #   区間定数倍: apply(l, r, x, 0)
    seg.prod(l, r)           # sum(a[l..r)) % mod
    seg.all_prod()
    seg.get(p) / seg.set(p, x)

    b, c は 0 以上 mod 未満で渡すこと。

    使用例:
    """

    def __init__(self, v, mod=998244353):
        if isinstance(v, int):
            v = [0] * v
        n = len(v)
        self.n = n
        self.mod = mod
        log = max(1, (n - 1).bit_length())
        size = 1 << log
        self.log = log
        self.size = size
        d = [0] * (2 * size)
        for i in range(n):
            d[size + i] = v[i] % mod
        for i in range(size - 1, 0, -1):
            d[i] = (d[2 * i] + d[2 * i + 1]) % mod
        self.d = d
        self.lb = [1] * (2 * size)   # 遅延: 掛ける値
        self.lc = [0] * (2 * size)   # 遅延: 足す値

    def _push(self, k, half):
        # ノード k の遅延を子（長さ half）へ
        lb = self.lb
        lc = self.lc
        b = lb[k]
        c = lc[k]
        if b == 1 and c == 0:
            return
        mod = self.mod
        d = self.d
        k2 = 2 * k
        d[k2] = (b * d[k2] + c * half) % mod
        lb[k2] = lb[k2] * b % mod
        lc[k2] = (lc[k2] * b + c) % mod
        k2 += 1
        d[k2] = (b * d[k2] + c * half) % mod
        lb[k2] = lb[k2] * b % mod
        lc[k2] = (lc[k2] * b + c) % mod
        lb[k] = 1
        lc[k] = 0

    def _push_range(self, l, r):
        push = self._push
        for i in range(self.log, 0, -1):
            if ((l >> i) << i) != l:
                push(l >> i, 1 << (i - 1))
            if ((r >> i) << i) != r:
                push((r - 1) >> i, 1 << (i - 1))

    def apply(self, l, r, b, c):
        if l >= r:
            return
        l += self.size
        r += self.size
        push = self._push
        for i in range(self.log, 0, -1):
            if ((l >> i) << i) != l:
                push(l >> i, 1 << (i - 1))
            if ((r >> i) << i) != r:
                push((r - 1) >> i, 1 << (i - 1))
        mod = self.mod
        d = self.d
        lb = self.lb
        lc = self.lc
        l2 = l
        r2 = r
        ln = 1
        while l < r:
            if l & 1:
                d[l] = (b * d[l] + c * ln) % mod
                lb[l] = lb[l] * b % mod
                lc[l] = (lc[l] * b + c) % mod
                l += 1
            if r & 1:
                r -= 1
                d[r] = (b * d[r] + c * ln) % mod
                lb[r] = lb[r] * b % mod
                lc[r] = (lc[r] * b + c) % mod
            l >>= 1
            r >>= 1
            ln <<= 1
        l = l2
        r = r2
        for i in range(1, self.log + 1):
            if ((l >> i) << i) != l:
                k = l >> i
                d[k] = (d[2 * k] + d[2 * k + 1]) % mod
            if ((r >> i) << i) != r:
                k = (r - 1) >> i
                d[k] = (d[2 * k] + d[2 * k + 1]) % mod

    def prod(self, l, r):
        if l >= r:
            return 0
        l += self.size
        r += self.size
        push = self._push
        for i in range(self.log, 0, -1):
            if ((l >> i) << i) != l:
                push(l >> i, 1 << (i - 1))
            if ((r >> i) << i) != r:
                push((r - 1) >> i, 1 << (i - 1))
        d = self.d
        res = 0
        while l < r:
            if l & 1:
                res += d[l]
                l += 1
            if r & 1:
                r -= 1
                res += d[r]
            l >>= 1
            r >>= 1
        return res % self.mod

    def all_prod(self):
        return self.d[1]

    def get(self, p):
        p += self.size
        self._push_range(p, p + 1)
        return self.d[p]

    def set(self, p, x):
        p += self.size
        self._push_range(p, p + 1)
        d = self.d
        mod = self.mod
        d[p] = x % mod
        p >>= 1
        while p:
            d[p] = (d[2 * p] + d[2 * p + 1]) % mod
            p >>= 1
