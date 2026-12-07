"""
Bostan-Mori 法: 線形漸化式の第 N 項 / 有理式 P(x)/Q(x) の x^N の係数
  d = 漸化式の項数として O(M(d) log N)。M(d) は多項式乗算のコスト
  （mod 998244353 かつ d が大きいときは NTT で O(d log d)、それ以外は愚直 O(d^2)）

bostan_mori(p, q, n, mod)
    [x^n] P(x) / Q(x) を返す。q[0] != 0 であること。

linear_recurrence(a, c, n, mod)
    a[i] = c[0]*a[i-1] + c[1]*a[i-2] + ... + c[d-1]*a[i-d]  （i >= d）
    を満たす数列の第 n 項（0-indexed）を返す。a は先頭 d 項以上。
    例: フィボナッチ  linear_recurrence([0, 1], [1, 1], n)
    係数 c が分からないときは berlekamp_massey.py で推定できる。

使用例:
"""

MOD = 998244353


def _prepare():
    cnt2 = 23
    e = pow(3, (MOD - 1) >> cnt2, MOD)
    ie = pow(e, MOD - 2, MOD)
    es = [0] * (cnt2 - 1)
    ies = [0] * (cnt2 - 1)
    for i in range(cnt2, 1, -1):
        es[i - 2] = e
        ies[i - 2] = ie
        e = e * e % MOD
        ie = ie * ie % MOD
    sum_e = [0] * (cnt2 - 1)
    sum_ie = [0] * (cnt2 - 1)
    now = 1
    inow = 1
    for i in range(cnt2 - 1):
        sum_e[i] = es[i] * now % MOD
        sum_ie[i] = ies[i] * inow % MOD
        now = now * ies[i] % MOD
        inow = inow * es[i] % MOD
    return sum_e, sum_ie


_SUM_E, _SUM_IE = _prepare()


def _butterfly(a):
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


def _butterfly_inv(a):
    """_butterfly の逆変換（1/n 倍はしない）"""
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


def _mul(a, b, mod):
    n = len(a)
    m = len(b)
    if n == 0 or m == 0:
        return []
    if mod != MOD or min(n, m) <= 40:
        res = [0] * (n + m - 1)
        for i in range(n):
            ai = a[i]
            if ai == 0:
                continue
            for j in range(m):
                res[i + j] += ai * b[j]
        return [x % mod for x in res]
    z = 1 << (n + m - 2).bit_length()
    fa = a + [0] * (z - n)
    fb = b + [0] * (z - m)
    _butterfly(fa)
    _butterfly(fb)
    for i in range(z):
        fa[i] = fa[i] * fb[i] % MOD
    _butterfly_inv(fa)
    iz = pow(z, MOD - 2, MOD)
    return [fa[i] * iz % MOD for i in range(n + m - 1)]



def bostan_mori(p, q, n, mod=MOD):
    """[x^n] P(x)/Q(x)  （q[0] != 0）"""
    p = [x % mod for x in p]
    q = [x % mod for x in q]
    assert q and q[0] != 0
    if mod == MOD and len(q) > 40:
        return _bostan_mori_ntt(p, q, n)
    while n > 0:
        # 分母分子に Q(-x) を掛けると分母が偶関数になる
        qm = [(-q[i]) % mod if i & 1 else q[i] for i in range(len(q))]
        u = _mul(p, qm, mod)
        v = _mul(q, qm, mod)
        p = u[n & 1::2]
        q = v[::2]
        n >>= 1
    if not p:
        return 0
    return p[0] * pow(q[0], mod - 2, mod) % mod


def _bostan_mori_ntt(p, q, n):
    # NTT 版。変換したままの形（点での値）で反復する。
    #   U(x) = P(x) Q(-x),  V(x^2) = Q(x) Q(-x)
    # Q(-x) の NTT は Q の NTT の隣どうしを入れ替えたもの。U の偶数次／奇数次部分と V の
    # 「半分の長さの NTT」は隣どうしの和・差・積から直接求まり、そこから元の長さの NTT へは
    # 半分の長さの NTT 2 回で戻せる（NTT doubling）。1 反復あたり長さ z の NTT 2 回相当。
    while n > 0 and len(p) >= len(q):
        # 分子の次数が分母以上の間は素直に 1 段ずつ進める
        qm = [(-q[i]) % MOD if i & 1 else q[i] for i in range(len(q))]
        u = _mul(p, qm, MOD)
        v = _mul(q, qm, MOD)
        p = u[n & 1::2]
        q = v[::2]
        n >>= 1
    if n == 0:
        return p[0] * pow(q[0], MOD - 2, MOD) % MOD if p else 0
    d = len(q)
    z = 2
    while z < 2 * d:
        z *= 2
    h = z >> 1
    # pt[j] = NTT の j 番目が表す点
    pt = [0] * z
    pt[1] = 1
    _butterfly(pt)
    inv2 = (MOD + 1) // 2
    inv2pt = [pow(2 * pt[2 * i], MOD - 2, MOD) for i in range(h)]
    zeta = pt[h]
    ih = pow(h, MOD - 2, MOD)
    tw = [ih] * h
    for i in range(1, h):
        tw[i] = tw[i - 1] * zeta % MOD
    fp = p + [0] * (z - len(p))
    fq = q + [0] * (z - len(q))
    _butterfly(fp)
    _butterfly(fq)
    while True:
        if n & 1:
            ph = [(fp[2 * i] * fq[2 * i + 1] - fp[2 * i + 1] * fq[2 * i]) % MOD * inv2pt[i] % MOD for i in range(h)]
        else:
            ph = [(fp[2 * i] * fq[2 * i + 1] + fp[2 * i + 1] * fq[2 * i]) % MOD * inv2 % MOD for i in range(h)]
        qh = [fq[2 * i] * fq[2 * i + 1] % MOD for i in range(h)]
        n >>= 1
        if n == 0:
            # 定数項 = 値の総和 / h
            return sum(ph) % MOD * pow(sum(qh) % MOD, MOD - 2, MOD) % MOD
        cp = ph[:]
        _butterfly_inv(cp)
        for i in range(h):
            cp[i] = cp[i] * tw[i] % MOD
        _butterfly(cp)
        fp = ph + cp
        cq = qh[:]
        _butterfly_inv(cq)
        for i in range(h):
            cq[i] = cq[i] * tw[i] % MOD
        _butterfly(cq)
        fq = qh + cq


def linear_recurrence(a, c, n, mod=MOD):
    """a[i] = Σ_j c[j] * a[i-1-j] を満たす数列の第 n 項"""
    d = len(c)
    if n < len(a):
        return a[n] % mod
    if d == 0:
        return 0
    # Q(x) = 1 - Σ c[j] x^(j+1),  P(x) = (A(x) * Q(x)) mod x^d
    q = [1] + [(-x) % mod for x in c]
    p = _mul([x % mod for x in a[:d]], q, mod)[:d]
    return bostan_mori(p, q, n, mod)
