"""
多項式の追加機能（mod 998244353、NTT 内蔵）
多項式は係数のリスト（f[i] が x^i の係数、0 <= f[i] < MOD）で表す。

product_all(polys)            : 多項式たちの総積（次数の和を N として O(N log^2 N)）
                                Π(1 + a_i x) のような「1次式の総積」→ 部分集合の積の和 などに使う
multipoint_evaluation(f, xs)  : [f(x) for x in xs]   O((N+M) log^2)
interpolate(xs, ys)           : f(xs[i]) = ys[i] を満たす次数 len(xs) 未満の多項式（xs は相異なること） O(N log^2 N)
sum_of_rationals(nums, dens)  : Σ nums[i] / dens[i] を通分した (分子, 分母)   O(N log^2 N)
sum_of_geometric(a, b, deg)   : Σ_i a[i] / (1 - b[i] x) の x^0..x^(deg-1) の係数
                                = [Σ_i a[i] * b[i]^k for k in range(deg)]   O((N + deg) log^2)
power_sums(b, deg)            : [Σ_i b[i]^k for k in range(deg)]

- 再帰は使っていない
- 目安（PyPy）: 1次式 2×10^5 個の総積、多点評価・補間 N = 2^16 がそれぞれ 1 秒以内

使用例:
"""
from collections import deque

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
    wrap = False
    if n + m - 2 == z >> 1:
        # 結果の長さが 2^k + 1（次数 2^(k-1) どうしの積など）のときは、長さ 2^k の巡回畳み込みで求め、
        # 折り返して先頭に重なった最高次の係数（= a[-1] * b[-1]）だけ後から直す。NTT の長さが半分で済む
        z >>= 1
        wrap = True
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
    if wrap:
        res = [x * iz % MOD for x in fa]
        top = a[-1] * b[-1] % MOD
        res[0] = (res[0] - top) % MOD
        res.append(top)
        return res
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


def product_all(polys):
    """多項式のリストの総積。空リストなら [1]"""
    if not polys:
        return [1]
    # 短いものどうしを掛けていく（キューで順に2つずつ併合）
    q = deque([x % MOD for x in p] for p in polys)
    while len(q) > 1:
        a = q.popleft()
        b = q.popleft()
        q.append(convolution(a, b))
    return q[0]


def _poly_rem(f, g):
    # f mod g（g の最高次係数は非零）
    n = len(f)
    m = len(g)
    if n < m:
        return f[:]
    k = n - m + 1
    if min(m, k) <= 32:
        f = f[:]
        ig = pow(g[-1], MOD - 2, MOD)
        for i in range(n - 1, m - 2, -1):
            c = f[i] * ig % MOD
            if c:
                off = i - (m - 1)
                for j in range(m):
                    f[off + j] = (f[off + j] - c * g[j]) % MOD
        return f[:m - 1]
    q = fps_mul(f[::-1][:k], fps_inv(g[::-1], k), k)[::-1]
    qg = convolution(q[:m - 1], g[:m - 1])
    return [(f[i] - qg[i]) % MOD if i < len(qg) else f[i] for i in range(m - 1)]


def _subproduct_tree(xs):
    # セグ木の形で Π(x - xs[i]) を持つ
    n = len(xs)
    size = 1
    while size < n:
        size *= 2
    tree = [[1]] * (2 * size)
    for i in range(n):
        tree[size + i] = [(-xs[i]) % MOD, 1]
    for i in range(size - 1, 0, -1):
        tree[i] = convolution(tree[2 * i], tree[2 * i + 1])
    return size, tree



def _eval_with_tree(f, n, size, tree):
    # 転置版の多点評価。tree[i] を逆順にすると Π(1 - x_j t)。
    # f(a) = [t^(m-1)] rev(f)(t) / (1 - a t) なので、根で rev(f) / Π(1 - x_j t) の上位 size 項を求め、
    # 子へは「もう片方の子の多項式」を掛けて必要な係数だけ取り出す（middle product）ことを繰り返す。
    m = max(len(f), size)
    rf = [0] * (m - len(f)) + f[::-1]
    root = tree[1][::-1]
    v = fps_mul(rf, fps_inv(_resize(root, m), m), m)
    cur = [v[m - size:]]
    k = size
    base = 1
    while k > 1:
        h = k >> 1
        nxt = []
        ik = pow(k, MOD - 2, MOD)
        for idx in range(len(cur)):
            if idx * k >= n:
                break
            c = cur[idx]
            node = base + idx
            pl = tree[2 * node]
            pr = tree[2 * node + 1]
            if (idx * k + h) >= n:
                # 右の子は空（多項式は 1）: 左の子は c の後半そのまま
                # 左の子 = Σ_d P_R[d] c[h + j - d], P_R = [1]
                nxt.append(c[h:])
                continue
            dl = len(pl) - 1
            dr = len(pr) - 1
            if k <= 32:
                # P_R, P_L は逆順（rev[d] = p[deg - d]）で掛ける
                cl = [0] * h
                cr = [0] * h
                for j in range(h):
                    s = 0
                    for d in range(dr + 1):
                        s += pr[dr - d] * c[h + j - d]
                    cl[j] = s % MOD
                    s = 0
                    for d in range(dl + 1):
                        s += pl[dl - d] * c[h + j - d]
                    cr[j] = s % MOD
            else:
                fc = c[:]
                butterfly(fc)
                a = pr[::-1] + [0] * (k - dr - 1)
                butterfly(a)
                for i in range(k):
                    a[i] = a[i] * fc[i] % MOD
                butterfly_inv(a)
                cl = [a[i] * ik % MOD for i in range(h, k)]
                a = pl[::-1] + [0] * (k - dl - 1)
                butterfly(a)
                for i in range(k):
                    a[i] = a[i] * fc[i] % MOD
                butterfly_inv(a)
                cr = [a[i] * ik % MOD for i in range(h, k)]
            nxt.append(cl)
            nxt.append(cr)
        cur = nxt
        base *= 2
        k = h
    return [cur[i][0] for i in range(n)]


def multipoint_evaluation(f, xs):
    """[f(x) for x in xs]"""
    n = len(xs)
    if n == 0:
        return []
    f = [c % MOD for c in f]
    if len(f) <= 32 or n <= 32:
        res = []
        for x in xs:
            v = 0
            for c in reversed(f):
                v = (v * x + c) % MOD
            res.append(v)
        return res
    size, tree = _subproduct_tree(xs)
    return _eval_with_tree(f, n, size, tree)


def interpolate(xs, ys):
    """f(xs[i]) = ys[i] となる次数 N 未満の多項式（長さ N の係数リスト）"""
    n = len(xs)
    if n == 0:
        return []
    size, tree = _subproduct_tree(xs)
    g = tree[1]
    dg = [g[i] * i % MOD for i in range(1, len(g))]
    # w[i] = g'(xs[i]) = Π_{j != i} (xs[i] - xs[j])
    if n <= 32:
        w = []
        for x in xs:
            v = 0
            for c in reversed(dg):
                v = (v * x + c) % MOD
            w.append(v)
    else:
        w = _eval_with_tree(dg, n, size, tree)
    num = [[0]] * (2 * size)
    for i in range(n):
        num[size + i] = [ys[i] % MOD * pow(w[i], MOD - 2, MOD) % MOD]
    for i in range(size - 1, 0, -1):
        num[i] = _cross_sum(num[2 * i], tree[2 * i], num[2 * i + 1], tree[2 * i + 1], False)[0]
    res = num[1][:n]
    return res + [0] * (n - len(res))


def _cross_sum(n1, d1, n2, d2, need_den):
    # (n1 * d2 + n2 * d1, d1 * d2 または None)。d1, d2 の NTT を使い回す
    la = max(len(n1) + len(d2), len(n2) + len(d1)) - 1
    ld = len(d1) + len(d2) - 1
    small = min(len(n1), len(n2), len(d1), len(d2)) <= 40
    z = 1 << (la - 1).bit_length()
    if small or (need_den and ld > z + 1) or max(len(d1), len(d2)) > z:
        a = convolution(n1, d2)
        b = convolution(n2, d1)
        if len(a) < len(b):
            a, b = b, a
        for j in range(len(b)):
            a[j] = (a[j] + b[j]) % MOD
        return a, (convolution(d1, d2) if need_den else None)
    f1 = n1 + [0] * (z - len(n1))
    f2 = n2 + [0] * (z - len(n2))
    g1 = d1 + [0] * (z - len(d1))
    g2 = d2 + [0] * (z - len(d2))
    butterfly(f1)
    butterfly(f2)
    butterfly(g1)
    butterfly(g2)
    iz = pow(z, MOD - 2, MOD)
    for i in range(z):
        f1[i] = (f1[i] * g2[i] + f2[i] * g1[i]) % MOD
    butterfly_inv(f1)
    num = [f1[i] * iz % MOD for i in range(la)]
    if not need_den:
        return num, None
    for i in range(z):
        g1[i] = g1[i] * g2[i] % MOD
    butterfly_inv(g1)
    if ld == z + 1:
        # 最高次の係数だけ折り返して先頭に重なるので直す
        den = [x * iz % MOD for x in g1]
        top = d1[-1] * d2[-1] % MOD
        den[0] = (den[0] - top) % MOD
        den.append(top)
    else:
        den = [g1[i] * iz % MOD for i in range(ld)]
    return num, den


def sum_of_rationals(nums, dens):
    """Σ nums[i] / dens[i] = P / Q となる (P, Q)。Q = Π dens[i]。空なら ([0], [1])"""
    if not nums:
        return [0], [1]
    q = deque(([x % MOD for x in a], [x % MOD for x in b]) for a, b in zip(nums, dens))
    while len(q) > 1:
        n1, d1 = q.popleft()
        n2, d2 = q.popleft()
        q.append(_cross_sum(n1, d1, n2, d2, True))
    return q[0]


def sum_of_geometric(a, b, deg):
    """[Σ_i a[i] * b[i]^k for k in range(deg)]"""
    if deg == 0:
        return []
    if not a:
        return [0] * deg
    p, q = sum_of_rationals([[x] for x in a], [[1, -y] for y in b])
    return fps_mul(p[:deg], fps_inv(_resize(q, deg), deg), deg)



def power_sums(b, deg):
    """[Σ_i b[i]^k for k in range(deg)]"""
    if deg == 0:
        return []
    n = len(b)
    if n == 0:
        return [0] * deg
    # Q = Π(1 - b_i x) とすると Σ 1/(1 - b_i x) = n - x Q'(x) / Q(x)
    q = product_all([[1, -y] for y in b])
    q = _resize(q, deg)
    dq = [q[i] * i % MOD for i in range(1, deg)]
    if not dq:
        return [n % MOD]
    r = fps_mul(dq, fps_inv(q, deg - 1), deg - 1)
    return [n % MOD] + [(MOD - x) % MOD for x in r]
