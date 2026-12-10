"""
形式的冪級数（FPS）  mod 998244353
多項式は係数のリスト f[i] = [x^i] f で表す。関数はすべて新しいリストを返す（引数は破壊しない）。
deg を省略すると len(f) 項まで求める。

convolution(a, b)          # 積  O(N log N)
fps_add(f, g) / fps_sub(f, g)
fps_mul(f, g, deg)         # f * g mod x^deg
fps_inv(f, deg)            # 1 / f            f[0] != 0             O(N log N)
fps_div(f, g, deg)         # f / g（冪級数として） g[0] != 0
fps_diff(f)                # 微分
fps_integral(f)            # 積分（定数項 0）
fps_log(f, deg)            # log f            f[0] == 1             O(N log N)
fps_exp(f, deg)            # exp f            f[0] == 0             O(N log N)
fps_pow(f, k, deg)         # f^k              k >= 0、f[0] は何でもよい  O(N log N)
fps_sqrt(f, deg)           # √f。存在しなければ None                 O(N log N)
poly_divmod(f, g)          # 多項式としての商と余り (q, r)。f = q*g + r, deg r < deg g
fps_eval(f, x)             # f(x)  O(N)
taylor_shift(f, c)         # f(x + c) の係数  O(N log N)

係数は 0 以上 MOD 未満に正規化して渡すこと（結果も正規化されている）。
目安（PyPy、N = 5e5）: inv 0.5 秒、log / sqrt 0.7 秒、exp / pow 1.6 秒。

使用例:
Σs[i+j]t[j]は求められないので、tを反転させる
ABC196-F Substring 2 https://atcoder.jp/contests/abc196/submissions/81383050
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


def convolution(a, b):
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
            if bj == 0:
                continue
            for i in range(n):
                res[i + j] += a[i] * bj
        return [x % MOD for x in res]
    z = 1 << (n + m - 2).bit_length()
    fa = a + [0] * (z - n)
    butterfly(fa)
    if a is b:
        fb = fa
    else:
        fb = b + [0] * (z - m)
        butterfly(fb)
    for i in range(z):
        fa[i] = fa[i] * fb[i] % MOD
    butterfly_inv(fa)
    iz = pow(z, MOD - 2, MOD)
    return [fa[i] * iz % MOD for i in range(n + m - 1)]


def _resize(f, deg):
    if len(f) >= deg:
        return f[:deg]
    return f + [0] * (deg - len(f))


def fps_add(f, g):
    if len(f) < len(g):
        f, g = g, f
    res = f[:]
    for i in range(len(g)):
        res[i] = (res[i] + g[i]) % MOD
    return res


def fps_sub(f, g):
    res = _resize(f, max(len(f), len(g)))
    for i in range(len(g)):
        res[i] = (res[i] - g[i]) % MOD
    return res


def fps_mul(f, g, deg=None):
    if deg is None:
        deg = max(len(f), len(g))
    return _resize(convolution(f[:deg], g[:deg]), deg)


def fps_inv(f, deg=None):
    """1 / f mod x^deg   （f[0] != 0）"""
    if deg is None:
        deg = len(f)
    assert f[0] % MOD != 0
    res = [pow(f[0], MOD - 2, MOD)]
    m = 1
    while m < deg:
        # res を m 項から 2m 項へ: g <- g - g * (f*g - 1)
        m2 = 2 * m
        x = _resize(f[:m2], m2)
        y = res + [0] * m
        butterfly(x)
        butterfly(y)
        for i in range(m2):
            x[i] = x[i] * y[i] % MOD
        butterfly_inv(x)
        iz = pow(m2, MOD - 2, MOD)
        for i in range(m):
            x[i] = 0
        for i in range(m, m2):
            x[i] = x[i] * iz % MOD
        butterfly(x)
        for i in range(m2):
            x[i] = x[i] * y[i] % MOD
        butterfly_inv(x)
        res.extend([-x[i] * iz % MOD for i in range(m, m2)])
        m = m2
    return res[:deg]


def fps_div(f, g, deg=None):
    """f / g mod x^deg   （g[0] != 0）"""
    if deg is None:
        deg = len(f)
    return fps_mul(f, fps_inv(g, deg), deg)


def fps_diff(f):
    return [f[i] * i % MOD for i in range(1, len(f))]


def fps_integral(f):
    n = len(f)
    inv = _inv_table(n)
    return [0] + [f[i] * inv[i + 1] % MOD for i in range(n)]


def fps_log(f, deg=None):
    """log f mod x^deg   （f[0] == 1）"""
    if deg is None:
        deg = len(f)
    assert f[0] % MOD == 1
    if deg == 1:
        return [0]
    f = _resize(f, deg)
    g = fps_mul(fps_diff(f), fps_inv(f, deg - 1), deg - 1)
    return fps_integral(g)


_INV = [0, 1]


def _inv_table(n):
    # 1..n の逆元（使い回す）
    inv = _INV
    for i in range(len(inv), n + 1):
        inv.append((MOD - MOD // i) * inv[MOD % i] % MOD)
    return inv


def fps_exp(f, deg=None):
    """exp f mod x^deg   （f[0] == 0）"""
    if deg is None:
        deg = len(f)
    assert len(f) == 0 or f[0] % MOD == 0
    if deg == 0:
        return []
    if deg == 1:
        return [1]
    # NTT の結果を使い回すニュートン法。b = exp f, c = 1/b を同時に倍の精度にしていく
    size = 2
    while size < deg:
        size *= 2
    f = _resize(f, size)
    inv = _inv_table(size)
    b = [1, f[1]]
    c = [1]
    z2 = [1, 1]
    m = 2
    while m < deg:
        m2 = 2 * m
        hm = m >> 1
        im = pow(m, MOD - 2, MOD)
        im2 = pow(m2, MOD - 2, MOD)
        y = b + [0] * m
        butterfly(y)
        # c を m/2 項から m 項へ
        z1 = z2
        z = [y[i] * z1[i] % MOD for i in range(m)]
        butterfly_inv(z)
        for i in range(hm):
            z[i] = 0
        for i in range(hm, m):
            z[i] = z[i] * im % MOD
        butterfly(z)
        for i in range(m):
            z[i] = z[i] * z1[i] % MOD
        butterfly_inv(z)
        c.extend([-z[i] * im % MOD for i in range(hm, m)])
        z2 = c + [0] * m
        butterfly(z2)
        # x = f' * b - b'  （巡回畳み込みで求め、折り返しを戻す）
        x = [f[i] * i % MOD for i in range(1, m)]
        x.append(0)
        butterfly(x)
        for i in range(m):
            x[i] = x[i] * y[i] % MOD
        butterfly_inv(x)
        w = [0] * m2
        for i in range(m - 1):
            w[m + i] = (x[i] * im - b[i + 1] * (i + 1)) % MOD
        w[m - 1] = x[m - 1] * im % MOD
        butterfly(w)
        for i in range(m2):
            w[i] = w[i] * z2[i] % MOD
        butterfly_inv(w)
        # 積分して f の上位を足す（下位 m 項は 0 になる）
        x = [0] * m2
        for i in range(m, m2):
            x[i] = (w[i - 1] * im2 % MOD * inv[i] + f[i]) % MOD
        butterfly(x)
        for i in range(m2):
            x[i] = x[i] * y[i] % MOD
        butterfly_inv(x)
        b.extend([x[i] * im2 % MOD for i in range(m, m2)])
        m = m2
    return b[:deg]


def fps_pow(f, k, deg=None):
    """f^k mod x^deg   （k >= 0。0^0 = 1 とする）"""
    if deg is None:
        deg = len(f)
    if deg == 0:
        return []
    if k == 0:
        return [1] + [0] * (deg - 1)
    n = len(f)
    lead = 0
    while lead < n and f[lead] % MOD == 0:
        lead += 1
    if lead == n or lead * k >= deg:
        return [0] * deg
    # f = c * x^lead * g （g[0] == 1）と分解して f^k = c^k * x^(lead*k) * exp(k log g)
    rest = deg - lead * k
    c = f[lead] % MOD
    ic = pow(c, MOD - 2, MOD)
    g = [x * ic % MOD for x in f[lead:lead + rest]]
    g = fps_log(g, rest)
    km = k % MOD
    g = fps_exp([x * km % MOD for x in g], rest)
    ck = pow(c, k, MOD)
    return [0] * (lead * k) + [x * ck % MOD for x in g]


def _mod_sqrt(a):
    # x^2 ≡ a (mod MOD) となる x。無ければ None（Tonelli-Shanks）
    a %= MOD
    if a < 2:
        return a
    if pow(a, (MOD - 1) >> 1, MOD) != 1:
        return None
    q = MOD - 1
    s = 0
    while q % 2 == 0:
        q >>= 1
        s += 1
    z = 2
    while pow(z, (MOD - 1) >> 1, MOD) == 1:
        z += 1
    c = pow(z, q, MOD)
    x = pow(a, (q + 1) >> 1, MOD)
    t = pow(a, q, MOD)
    while t != 1:
        i = 0
        u = t
        while u != 1:
            u = u * u % MOD
            i += 1
        b = pow(c, 1 << (s - i - 1), MOD)
        x = x * b % MOD
        c = b * b % MOD
        t = t * c % MOD
        s = i
    return x


def fps_sqrt(f, deg=None):
    """g*g = f mod x^deg となる g（のひとつ）。存在しなければ None"""
    if deg is None:
        deg = len(f)
    n = len(f)
    lead = 0
    while lead < n and f[lead] % MOD == 0:
        lead += 1
    if lead == n or lead >= deg:
        return [0] * deg
    if lead % 2:
        return None
    r = _mod_sqrt(f[lead])
    if r is None:
        return None
    rest = deg - lead // 2
    size = 1
    while size < rest:
        size *= 2
    g = _resize(f[lead:lead + rest], size)
    # h = √g と ih = 1/h を同時に倍の精度にしていく:  h <- h - (h^2 - g) * ih / 2
    h = [r]
    ih = [pow(r, MOD - 2, MOD)]
    inv2 = (MOD + 1) >> 1
    m = 1
    while m < rest:
        m2 = 2 * m
        im2 = pow(m2, MOD - 2, MOD)
        # d = (h^2 - g) の m..2m-1 次（下位 m 項は 0）
        hh = h + [0] * m
        butterfly(hh)
        for i in range(m2):
            hh[i] = hh[i] * hh[i] % MOD
        butterfly_inv(hh)
        d = [(hh[i] * im2 - g[i]) % MOD for i in range(m, m2)]
        d.extend([0] * m)
        y = ih + [0] * m
        butterfly(y)
        butterfly(d)
        for i in range(m2):
            d[i] = d[i] * y[i] % MOD
        butterfly_inv(d)
        c = inv2 * im2 % MOD
        h.extend([-d[i] * c % MOD for i in range(m)])
        m = m2
        if m >= rest:
            break
        # ih を m/2 項から m 項へ（新しい h を使う。y = NTT(ih) を使い回す）
        x = h[:]
        butterfly(x)
        for i in range(m):
            x[i] = x[i] * y[i] % MOD
        butterfly_inv(x)
        hm = m >> 1
        for i in range(hm):
            x[i] = 0
        for i in range(hm, m):
            x[i] = x[i] * im2 % MOD
        butterfly(x)
        for i in range(m):
            x[i] = x[i] * y[i] % MOD
        butterfly_inv(x)
        ih.extend([-x[i] * im2 % MOD for i in range(hm, m)])
    return [0] * (lead // 2) + h[:rest]


def poly_divmod(f, g):
    """
    多項式の割り算  f = q * g + r （deg r < deg g） となる (q, r)
    末尾の 0（高次の 0 係数）は取り除いて返す。g は 0 多項式でないこと。
    """
    f = [x % MOD for x in f]
    g = [x % MOD for x in g]
    while f and f[-1] == 0:
        f.pop()
    while g and g[-1] == 0:
        g.pop()
    assert g
    n = len(f)
    m = len(g)
    if n < m:
        return [], f
    k = n - m + 1
    q = fps_mul(f[::-1][:k], fps_inv(g[::-1], k), k)[::-1]
    qg = convolution(q, g)
    r = [(f[i] - qg[i]) % MOD for i in range(m - 1)]
    while r and r[-1] == 0:
        r.pop()
    return q, r


def fps_eval(f, x):
    res = 0
    for c in reversed(f):
        res = (res * x + c) % MOD
    return res


def taylor_shift(f, c):
    """f(x + c) の係数列"""
    n = len(f)
    if n == 0:
        return []
    c %= MOD
    fact = [1] * n
    for i in range(1, n):
        fact[i] = fact[i - 1] * i % MOD
    ifact = [1] * n
    ifact[n - 1] = pow(fact[n - 1], MOD - 2, MOD)
    for i in range(n - 1, 0, -1):
        ifact[i - 1] = ifact[i] * i % MOD
    # g[n-1-i] = f[i] * i!,  h[j] = c^j / j!  として (g*h)[n-1-k] / k! が答え
    a = [f[n - 1 - i] * fact[n - 1 - i] % MOD for i in range(n)]
    b = [0] * n
    p = 1
    for j in range(n):
        b[j] = p * ifact[j] % MOD
        p = p * c % MOD
    ab = convolution(a, b)
    return [ab[n - 1 - k] * ifact[k] % MOD for k in range(n)]
