"""
集合冪級数（Set Power Series）
長さ 2^n のリスト f（f[S] が集合 S の係数）を、積を subset convolution として扱う。
  (f * g)[S] = Σ_{T ⊆ S} f[T] * g[S \\ T]

subset_convolution(a, b, mod)  : 上の積                          O(n^2 2^n)
sps_inv(f, mod)                : f * g = 1 となる g（f[0] が mod で可逆）  O(n^2 2^n)
sps_exp(f, mod)                : exp(f) = Σ f^k / k!  （f[0] == 0）       O(n^2 2^n)
                                 exp(f)[S] = 「S をいくつかの非空集合に分割し、各ブロック B に f[B] を掛けた積」の総和
                                 例: f[S] = (S が連結な辺集合の数) なら exp(f)[S] = S 上の全グラフの数
sps_log(f, mod)                : exp の逆（f[0] == 1）                    O(n^2 2^n)
                                 例: f[S] = S 上のグラフの数 → log(f)[S] = S 上の連結グラフの数
sps_compose_egf(c, g, mod)     : Σ_k c[k] * g^k / k!  （g[0] == 0、c は長さ n+1 以上）  O(n^2 2^n)
                                 = 「S を k 個の非空ブロックに分割したとき重み c[k]」の総和
sps_compose_poly(p, g, mod)    : 多項式 p(x) = Σ p[i] x^i に g を代入した p(g)（g[0] は任意）
                                 O(n^2 2^n + n * deg p)

mod は素数である必要はない（割り算をしない）。sps_inv だけ f[0] の逆元を使う。
n = 20 で PyPy 数秒が目安。

使用例:
"""

MOD = 998244353


def _popcount_table(size):
    pc = [0] * size
    for i in range(1, size):
        pc[i] = pc[i >> 1] + (i & 1)
    return pc


def subset_convolution(a, b, mod=MOD):
    size = len(a)
    n = size.bit_length() - 1
    if n <= 3:
        res = [0] * size
        for s in range(size):
            t = s
            v = a[0] * b[s]
            while t:
                v += a[t] * b[s ^ t]
                t = (t - 1) & s
            res[s] = v % mod
        return res
    pc = _popcount_table(size)
    # ランク付きゼータ変換: fa[m] は長さ n+1 のリスト（popcount ごと）を1次元に並べたもの
    w = n + 1
    fa = [0] * (size * w)
    fb = [0] * (size * w)
    for m in range(size):
        fa[m * w + pc[m]] = a[m] % mod
        fb[m * w + pc[m]] = b[m] % mod
    for f in (fa, fb):
        for i in range(n):
            bit = 1 << i
            for m in range(size):
                if m & bit:
                    src = (m ^ bit) * w
                    dst = m * w
                    # popcount が pc[m] 以下の成分だけ意味がある
                    for k in range(pc[m]):
                        f[dst + k] += f[src + k]
        for i in range(size * w):
            f[i] %= mod
    # 各 m でランクについての畳み込み（必要な次数 pc[m]..n だけ）
    fc = [0] * (size * w)
    for m in range(size):
        base = m * w
        p = pc[m]
        ra = fa[base:base + p + 1]
        rb = fb[base:base + p + 1]
        for k in range(p, n + 1):
            v = 0
            lo = k - p
            for i in range(lo, p + 1):
                v += ra[i] * rb[k - i]
            fc[base + k] = v % mod
    # メビウス変換（次数 pc[m] 以上の成分のみ）
    for i in range(n):
        bit = 1 << i
        for m in range(size):
            if m & bit:
                src = (m ^ bit) * w
                dst = m * w
                for k in range(pc[m], w):
                    fc[dst + k] -= fc[src + k]
    return [fc[m * w + pc[m]] % mod for m in range(size)]


def sps_inv(f, mod=MOD):
    size = len(f)
    c = pow(f[0], -1, mod)
    # f[0] = 1 に正規化して、上位半分を順に決める: h_hi = -h_lo * h_lo * f_hi
    res = [1]
    k = 1
    while k < size:
        hi = [f[i] * c % mod for i in range(k, 2 * k)]
        t = subset_convolution(subset_convolution(res, res, mod), hi, mod)
        res.extend([(-x) % mod for x in t])
        k *= 2
    return [x * c % mod for x in res]


def sps_exp(f, mod=MOD):
    assert f[0] % mod == 0
    size = len(f)
    res = [1 % mod]
    k = 1
    while k < size:
        # 最上位の要素を含む集合: その要素を含むブロック (f_hi) × 残りの exp
        res.extend(subset_convolution(res, f[k:2 * k], mod))
        k *= 2
    return res


def sps_log(f, mod=MOD):
    assert f[0] % mod == 1
    size = len(f)
    res = [0]
    k = 1
    while k < size:
        # f_hi = f_lo * g_hi  →  g_hi = f_hi / f_lo
        res.extend(subset_convolution(f[k:2 * k], sps_inv(f[:k], mod), mod))
        k *= 2
    return res


def sps_compose_egf(c, g, mod=MOD):
    """Σ_k c[k] * g^k / k!   （g[0] == 0）"""
    assert g[0] % mod == 0
    size = len(g)
    n = size.bit_length() - 1
    c = list(c[:n + 1]) + [0] * max(0, n + 1 - len(c))
    # h[d] = 「c を d 回微分したもの」に g を代入した結果（下位 i 変数ぶん）
    h = [[c[d] % mod] for d in range(n + 1)]
    for i in range(n):
        gi = g[1 << i: 2 << i]
        nh = []
        for d in range(n - i):
            nh.append(h[d] + subset_convolution(h[d + 1], gi, mod))
        h = nh
    return h[0]


def sps_compose_poly(p, g, mod=MOD):
    """多項式 p に g を代入した p(g)"""
    size = len(g)
    n = size.bit_length() - 1
    a = g[0] % mod
    # c[d] = p の d 階微分の a での値。 p(a + x) = Σ c[d] x^d / d!
    c = []
    q = [x % mod for x in p]
    for d in range(n + 1):
        v = 0
        for x in reversed(q):
            v = (v * a + x) % mod
        c.append(v)
        q = [q[i] * i % mod for i in range(1, len(q))]
    g0 = list(g)
    g0[0] = 0
    return sps_compose_egf(c, g0, mod)
