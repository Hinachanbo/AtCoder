"""
畳み込み（NTT）
  c[k] = Σ_{i+j=k} a[i] * b[j]   O((N+M) log(N+M))

convolution(a, b)                 # mod 998244353
convolution_mod(a, b, mod)        # 任意 mod（10^9+7 など）。3つの NTT 素数で畳み込んで Garner で復元。約3倍遅い
convolution_ll(a, b)              # mod を取らない整数の畳み込み（結果の絶対値が 約5.9e25 未満であること）

butterfly(a) / butterfly_inv(a)   # 長さが2冪のリストをその場で NTT / 逆 NTT（逆は 1/n 倍しないことに注意）

- 入力は負の数や MOD 以上の数でもよい（内部で mod を取る）
- 片方が短いときは愚直 O(NM) に切り替える

使用例:
"""

MOD = 998244353


def _prepare(mod, g):
    # sum_e / sum_ie: バタフライ演算で使う回転因子の表
    cnt2 = ((mod - 1) & -(mod - 1)).bit_length() - 1
    e = pow(g, (mod - 1) >> cnt2, mod)
    ie = pow(e, mod - 2, mod)
    es = [0] * (cnt2 - 1)
    ies = [0] * (cnt2 - 1)
    for i in range(cnt2, 1, -1):
        es[i - 2] = e
        ies[i - 2] = ie
        e = e * e % mod
        ie = ie * ie % mod
    sum_e = [0] * (cnt2 - 1)
    sum_ie = [0] * (cnt2 - 1)
    now = 1
    inow = 1
    for i in range(cnt2 - 1):
        sum_e[i] = es[i] * now % mod
        sum_ie[i] = ies[i] * inow % mod
        now = now * ies[i] % mod
        inow = inow * es[i] % mod
    return sum_e, sum_ie


_SUM_E, _SUM_IE = _prepare(MOD, 3)


def butterfly(a):
    """長さ 2^h のリスト a をその場で NTT する（出力はビット反転順、値は 0 以上 MOD 未満）"""
    n = len(a)
    h = (n - 1).bit_length()
    sum_e = _SUM_E
    lazy = 0
    for ph in range(1, h + 1):
        w = 1 << (ph - 1)
        p = 1 << (h - ph)
        if p == 1:
            # 最終段。ここで全要素を 0 以上 MOD 未満に戻す
            now = 1
            for s in range(w):
                i = s << 1
                l = a[i]
                r = a[i + 1] * now % MOD
                a[i] = (l + r) % MOD
                a[i + 1] = (l - r) % MOD
                now = now * sum_e[(~s & -~s).bit_length() - 1] % MOD
            break
        # 途中の段では和・差の mod を省く（絶対値は 1 段ごとに高々 MOD ずつ増える）
        for i in range(p):
            l = a[i]
            r = a[i + p]
            a[i] = l + r
            a[i + p] = l - r
        now = sum_e[0]
        for s in range(1, w):
            offset = s << (h - ph + 1)
            for i in range(offset, offset + p):
                l = a[i]
                r = a[i + p] * now % MOD
                a[i] = l + r
                a[i + p] = l - r
            now = now * sum_e[(~s & -~s).bit_length() - 1] % MOD
        lazy += 1
        if lazy == 5:
            # 絶対値が 6 * MOD 以下のうちに戻す（積が 64bit に収まるように）
            lazy = 0
            for i in range(n):
                a[i] %= MOD


def butterfly_inv(a):
    """butterfly の逆変換（1/n 倍はしない）"""
    n = len(a)
    h = (n - 1).bit_length()
    if h == 1:
        l = a[0]
        r = a[1]
        a[0] = (l + r) % MOD
        a[1] = (l - r) % MOD
        return
    sum_ie = _SUM_IE
    for ph in range(h, 0, -1):
        w = 1 << (ph - 1)
        p = 1 << (h - ph)
        if p == 1:
            inow = 1
            for s in range(w):
                i = s << 1
                l = a[i]
                r = a[i + 1]
                a[i] = l + r
                a[i + 1] = (l - r) * inow % MOD
                inow = inow * sum_ie[(~s & -~s).bit_length() - 1] % MOD
            continue
        for i in range(p):
            l = a[i]
            r = a[i + p]
            a[i] = (l + r) % MOD
            a[i + p] = (l - r) % MOD
        inow = sum_ie[0]
        for s in range(1, w):
            offset = s << (h - ph + 1)
            for i in range(offset, offset + p):
                l = a[i]
                r = a[i + p]
                a[i] = (l + r) % MOD
                a[i + p] = (l - r) * inow % MOD
            inow = inow * sum_ie[(~s & -~s).bit_length() - 1] % MOD


def _naive(a, b, mod):
    n = len(a)
    m = len(b)
    if n < m:
        a, b = b, a
        n, m = m, n
    res = [0] * (n + m - 1)
    for j in range(m):
        bj = b[j]
        if bj == 0:
            continue
        for i in range(n):
            res[i + j] += a[i] * bj
    return [x % mod for x in res]


def convolution(a, b):
    """mod 998244353 での畳み込み。長さ len(a) + len(b) - 1 のリストを返す"""
    n = len(a)
    m = len(b)
    if n == 0 or m == 0:
        return []
    if min(n, m) <= 40:
        return _naive([x % MOD for x in a], [x % MOD for x in b], MOD)
    z = 1 << (n + m - 2).bit_length()
    fa = [x % MOD for x in a] + [0] * (z - n)
    butterfly(fa)
    if a is b:
        fb = fa
    else:
        fb = [x % MOD for x in b] + [0] * (z - m)
        butterfly(fb)
    for i in range(z):
        fa[i] = fa[i] * fb[i] % MOD
    butterfly_inv(fa)
    iz = pow(z, MOD - 2, MOD)
    return [fa[i] * iz % MOD for i in range(n + m - 1)]


class _NTT:
    """任意の NTT 素数用（convolution_mod の内部で使う）"""

    def __init__(self, mod, g):
        self.mod = mod
        self.sum_e, self.sum_ie = _prepare(mod, g)

    def butterfly(self, a):
        mod = self.mod
        n = len(a)
        h = (n - 1).bit_length()
        sum_e = self.sum_e
        lazy = 0
        for ph in range(1, h + 1):
            w = 1 << (ph - 1)
            p = 1 << (h - ph)
            if p == 1:
                now = 1
                for s in range(w):
                    i = s << 1
                    l = a[i]
                    r = a[i + 1] * now % mod
                    a[i] = (l + r) % mod
                    a[i + 1] = (l - r) % mod
                    now = now * sum_e[(~s & -~s).bit_length() - 1] % mod
                break
            for i in range(p):
                l = a[i]
                r = a[i + p]
                a[i] = l + r
                a[i + p] = l - r
            now = sum_e[0]
            for s in range(1, w):
                offset = s << (h - ph + 1)
                for i in range(offset, offset + p):
                    l = a[i]
                    r = a[i + p] * now % mod
                    a[i] = l + r
                    a[i + p] = l - r
                now = now * sum_e[(~s & -~s).bit_length() - 1] % mod
            lazy += 1
            if lazy == 5:
                lazy = 0
                for i in range(n):
                    a[i] %= mod

    def butterfly_inv(self, a):
        mod = self.mod
        n = len(a)
        h = (n - 1).bit_length()
        sum_ie = self.sum_ie
        for ph in range(h, 0, -1):
            w = 1 << (ph - 1)
            p = 1 << (h - ph)
            inow = 1
            for s in range(w):
                offset = s << (h - ph + 1)
                for i in range(offset, offset + p):
                    l = a[i]
                    r = a[i + p]
                    a[i] = (l + r) % mod
                    a[i + p] = (l - r) * inow % mod
                inow = inow * sum_ie[(~s & -~s).bit_length() - 1] % mod

    def convolution(self, a, b):
        mod = self.mod
        n = len(a)
        m = len(b)
        z = 1 << (n + m - 2).bit_length()
        fa = [x % mod for x in a] + [0] * (z - n)
        fb = [x % mod for x in b] + [0] * (z - m)
        self.butterfly(fa)
        self.butterfly(fb)
        for i in range(z):
            fa[i] = fa[i] * fb[i] % mod
        self.butterfly_inv(fa)
        iz = pow(z, mod - 2, mod)
        return [fa[i] * iz % mod for i in range(n + m - 1)]


_M1 = 167772161
_M2 = 469762049
_M3 = 754974721
_NTTS = None


def _convolution_3mod(a, b):
    # 3つの素数それぞれでの畳み込み結果から、真の値 (< M1*M2*M3) を復元する
    global _NTTS
    if _NTTS is None:
        _NTTS = (_NTT(_M1, 3), _NTT(_M2, 3), _NTT(_M3, 11))  # それぞれの原始根
    c1 = _NTTS[0].convolution(a, b)
    c2 = _NTTS[1].convolution(a, b)
    c3 = _NTTS[2].convolution(a, b)
    i12 = pow(_M1, _M2 - 2, _M2)
    m12 = _M1 * _M2
    i123 = pow(m12 % _M3, _M3 - 2, _M3)
    res = [0] * len(c1)
    for i in range(len(c1)):
        x = c1[i]
        v2 = (c2[i] - x) * i12 % _M2
        x += v2 * _M1
        v3 = (c3[i] - x) * i123 % _M3
        res[i] = x + v3 * m12
    return res


def convolution_mod(a, b, mod):
    """任意 mod での畳み込み（mod は 2^31 未満程度、長さの和は 2^24 以下）"""
    n = len(a)
    m = len(b)
    if n == 0 or m == 0:
        return []
    a = [x % mod for x in a]
    b = [x % mod for x in b]
    if min(n, m) <= 40:
        return _naive(a, b, mod)
    return [x % mod for x in _convolution_3mod(a, b)]


def convolution_ll(a, b):
    """
    mod を取らない整数の畳み込み（負の数も可）
    結果の各要素の絶対値が M1*M2*M3/2 ≒ 2.9e25 未満であること
    """
    n = len(a)
    m = len(b)
    if n == 0 or m == 0:
        return []
    if min(n, m) <= 40:
        if n < m:
            a, b = b, a
            n, m = m, n
        res = [0] * (n + m - 1)
        for j in range(m):
            bj = b[j]
            for i in range(n):
                res[i + j] += a[i] * bj
        return res
    full = _M1 * _M2 * _M3
    half = full >> 1
    return [x - full if x > half else x for x in _convolution_3mod(a, b)]
