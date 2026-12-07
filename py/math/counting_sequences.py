"""
数え上げでよく出る数列（スターリング数・ベル数・分割数・ベルヌーイ数）

■ mod 998244353 専用（NTT を使う。1行ぶん O(N log N)）
stirling1_row(n, signed=False) : 第1種スターリング数 c(n, k)  (k = 0..n)
                                 x(x+1)...(x+n-1) = Σ c(n,k) x^k。 n 個を k 個の巡回列に分ける方法の数
                                 signed=True なら x(x-1)...(x-n+1) の係数 s(n,k) = (-1)^(n-k) c(n,k)
stirling2_row(n)               : 第2種スターリング数 S(n, k)  (k = 0..n)
                                 区別できる n 個を、区別しない k 個の空でないグループに分ける方法の数
bell_numbers(n)                : ベル数 B_0..B_n （n 個をいくつかのグループに分ける方法の数）
partition_numbers(n)           : 分割数 p(0)..p(n) （n を正整数の和で表す方法の数。順序は区別しない）
bernoulli_numbers(n)           : ベルヌーイ数 B_0..B_n （B_1 = -1/2 の流儀）

■ 任意 mod（漸化式。O(N^2) など）
stirling1_table(n, mod)   : t[i][j] = c(i, j)  (0 <= j <= i <= n)   符号なし
stirling2_table(n, mod)   : t[i][j] = S(i, j)
bell_numbers_mod(n, mod)  : B_0..B_n   O(N^2)
partition_numbers_mod(n, mod) : p(0)..p(n)   五角数定理 O(N√N)
partition_table(n, m, mod): t[i][j] = 「i を j 個以下の正整数の和で表す方法の数」 (0<=i<=n, 0<=j<=m)  O(NM)
                            （= i を「各部分が j 以下」で分割する方法の数）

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


_INV = [0, 1]


def _inv_table(n):
    # 1..n の逆元（使い回す）
    inv = _INV
    for i in range(len(inv), n + 1):
        inv.append((MOD - MOD // i) * inv[MOD % i] % MOD)
    return inv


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


def _fact_table(n):
    fact = [1] * (n + 1)
    for i in range(1, n + 1):
        fact[i] = fact[i - 1] * i % MOD
    ifact = [1] * (n + 1)
    ifact[n] = pow(fact[n], MOD - 2, MOD)
    for i in range(n, 0, -1):
        ifact[i - 1] = ifact[i] * i % MOD
    return fact, ifact


def stirling1_row(n, signed=False):
    """第1種スターリング数の n 行目 [c(n,0), ..., c(n,n)]   O(N log N)"""
    if n == 0:
        return [1]
    fact, ifact = _fact_table(n)
    # f = P_m(x) = x(x+1)...(x+m-1) をダブリングで作る: P_2m(x) = P_m(x) * P_m(x+m)
    f = [0, 1]
    m = 1
    for bit in range(n.bit_length() - 2, -1, -1):
        # g(x) = f(x + m)
        k = len(f)
        a = [f[k - 1 - i] * fact[k - 1 - i] % MOD for i in range(k)]
        b = [0] * k
        p = 1
        for j in range(k):
            b[j] = p * ifact[j] % MOD
            p = p * m % MOD
        ab = convolution(a, b)
        g = [ab[k - 1 - i] * ifact[i] % MOD for i in range(k)]
        f = convolution(f, g)
        m *= 2
        if (n >> bit) & 1:
            # (x + m) を掛ける
            h = [0] * (len(f) + 1)
            for i in range(len(f)):
                h[i + 1] = f[i]
                h[i] = (h[i] + f[i] * m) % MOD
            f = h
            m += 1
    if signed:
        for k in range(n + 1):
            if (n - k) & 1 and f[k]:
                f[k] = MOD - f[k]
    return f


def stirling2_row(n):
    """第2種スターリング数の n 行目 [S(n,0), ..., S(n,n)]   O(N log N)"""
    fact, ifact = _fact_table(n)
    # S(n,k) = Σ_i (-1)^(k-i) i^n / (i! (k-i)!)
    a = [pow(i, n, MOD) * ifact[i] % MOD for i in range(n + 1)]
    b = [ifact[i] if i % 2 == 0 else (MOD - ifact[i]) % MOD for i in range(n + 1)]
    return convolution(a, b)[:n + 1]


def bell_numbers(n):
    """ベル数 [B_0, ..., B_n]   O(N log N)"""
    fact, ifact = _fact_table(n)
    # Σ B_n x^n / n! = exp(e^x - 1)
    f = ifact[:n + 1]
    f[0] = 0
    g = fps_exp(f, n + 1)
    return [g[i] * fact[i] % MOD for i in range(n + 1)]


def partition_numbers(n):
    """分割数 [p(0), ..., p(n)]   O(N log N)"""
    # 1 / Π(1 - x^k)。分母は五角数定理で Σ (-1)^k x^(k(3k±1)/2)
    f = [0] * (n + 1)
    f[0] = 1
    k = 1
    while k * (3 * k - 1) // 2 <= n:
        sgn = MOD - 1 if k & 1 else 1
        f[k * (3 * k - 1) // 2] = sgn
        if k * (3 * k + 1) // 2 <= n:
            f[k * (3 * k + 1) // 2] = sgn
        k += 1
    return fps_inv(f, n + 1)


def bernoulli_numbers(n):
    """ベルヌーイ数 [B_0, ..., B_n]（B_1 = -1/2）   O(N log N)"""
    fact, ifact = _fact_table(n + 1)
    # Σ B_n x^n / n! = x / (e^x - 1)
    f = [ifact[i + 1] for i in range(n + 1)]
    g = fps_inv(f, n + 1)
    return [g[i] * fact[i] % MOD for i in range(n + 1)]


def stirling1_table(n, mod):
    """t[i][j] = c(i, j)（符号なし第1種）  O(N^2)"""
    t = [[0] * (i + 1) for i in range(n + 1)]
    t[0][0] = 1 % mod
    for i in range(1, n + 1):
        prev = t[i - 1]
        cur = t[i]
        for j in range(1, i):
            cur[j] = (prev[j - 1] + (i - 1) * prev[j]) % mod
        cur[i] = 1 % mod
    return t


def stirling2_table(n, mod):
    """t[i][j] = S(i, j)（第2種）  O(N^2)"""
    t = [[0] * (i + 1) for i in range(n + 1)]
    t[0][0] = 1 % mod
    for i in range(1, n + 1):
        prev = t[i - 1]
        cur = t[i]
        for j in range(1, i):
            cur[j] = (prev[j - 1] + j * prev[j]) % mod
        cur[i] = 1 % mod
    return t


def bell_numbers_mod(n, mod):
    """ベル数 [B_0, ..., B_n]（任意 mod）  ベルの三角形で O(N^2)"""
    res = [1 % mod]
    row = [1 % mod]
    for _ in range(n):
        nxt = [row[-1]]
        for x in row:
            nxt.append((nxt[-1] + x) % mod)
        row = nxt
        res.append(row[0])
    return res


def partition_numbers_mod(n, mod):
    """分割数 [p(0), ..., p(n)]（任意 mod）  五角数定理で O(N√N)"""
    p = [0] * (n + 1)
    p[0] = 1 % mod
    for i in range(1, n + 1):
        s = 0
        k = 1
        while True:
            g = k * (3 * k - 1) // 2
            if g > i:
                break
            if k & 1:
                s += p[i - g]
            else:
                s -= p[i - g]
            g += k
            if g <= i:
                if k & 1:
                    s += p[i - g]
                else:
                    s -= p[i - g]
            k += 1
        p[i] = s % mod
    return p


def partition_table(n, m, mod):
    """t[i][j] = i を j 個以下の正整数の和に分割する方法の数  (0<=i<=n, 0<=j<=m)  O(NM)"""
    t = [[0] * (m + 1) for _ in range(n + 1)]
    for j in range(m + 1):
        t[0][j] = 1 % mod
    for i in range(1, n + 1):
        ti = t[i]
        for j in range(1, m + 1):
            v = ti[j - 1]
            if i >= j:
                v += t[i - j][j]
            ti[j] = v % mod
    return t
