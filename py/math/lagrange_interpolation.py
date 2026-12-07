"""
ラグランジュ補間（mod は素数）
n 個の点 (x_i, y_i) を通る n-1 次以下の多項式 f はただ一つに定まる。

lagrange_eval_arith(y, t, mod, a=0, d=1)
    評価点が等差数列 x_i = a + i*d のとき（既定は x_i = 0, 1, ..., n-1）に f(t) を求める。O(N)
    「答えが N の k 次多項式になる」問題で、小さい N について k+1 個求めて大きい N の値を得るのに使う。
    例: Σ_{i=1..N} i^k は N の k+1 次多項式 → y[0..k+1] を求めて lagrange_eval_arith(y, N)
    n <= mod かつ d が mod の倍数でないこと。

lagrange_eval(xs, ys, t, mod)
    一般の（相異なる）評価点で f(t) を求める。O(N^2)

lagrange_polynomial(xs, ys, mod)
    f の係数列（長さ n、低次から）を求める。O(N^2)

使用例:
"""


def lagrange_eval_arith(y, t, mod=998244353, a=0, d=1):
    n = len(y)
    if n == 0:
        return 0
    # x_i = i の場合に帰着
    if a != 0 or d != 1:
        t = (t - a) * pow(d, mod - 2, mod)
    t %= mod
    if t < n:
        return y[t] % mod
    # pre[i] = Π_{j<i} (t - j),  suf[i] = Π_{j>=i} (t - j)
    pre = [1] * (n + 1)
    for i in range(n):
        pre[i + 1] = pre[i] * (t - i) % mod
    suf = [1] * (n + 1)
    for i in range(n - 1, -1, -1):
        suf[i] = suf[i + 1] * (t - i) % mod
    fact = [1] * n
    for i in range(1, n):
        fact[i] = fact[i - 1] * i % mod
    ifact = [1] * n
    ifact[n - 1] = pow(fact[n - 1], mod - 2, mod)
    for i in range(n - 1, 0, -1):
        ifact[i - 1] = ifact[i] * i % mod
    res = 0
    for i in range(n):
        v = y[i] * pre[i] % mod * suf[i + 1] % mod * ifact[i] % mod * ifact[n - 1 - i] % mod
        if (n - 1 - i) & 1:
            res -= v
        else:
            res += v
    return res % mod


def lagrange_eval(xs, ys, t, mod=998244353):
    n = len(xs)
    t %= mod
    res = 0
    for i in range(n):
        xi = xs[i]
        num = 1
        den = 1
        for j in range(n):
            if j != i:
                num = num * (t - xs[j]) % mod
                den = den * (xi - xs[j]) % mod
        res += ys[i] * num % mod * pow(den, mod - 2, mod)
    return res % mod


def lagrange_polynomial(xs, ys, mod=998244353):
    n = len(xs)
    if n == 0:
        return []
    # P(x) = Π (x - x_i)
    P = [0] * (n + 1)
    P[0] = 1
    for i in range(n):
        x = xs[i] % mod
        for k in range(i + 1, 0, -1):
            P[k] = (P[k - 1] - P[k] * x) % mod
        P[0] = -P[0] * x % mod
    res = [0] * n
    Q = [0] * n
    for i in range(n):
        x = xs[i] % mod
        # Q(x) = P(x) / (x - x_i) を組立除法で求める
        c = 0
        for k in range(n, 0, -1):
            c = (P[k] + c * x) % mod
            Q[k - 1] = c
        # den = Q(x_i) = Π_{j != i} (x_i - x_j)
        den = 0
        for k in range(n - 1, -1, -1):
            den = (den * x + Q[k]) % mod
        coef = ys[i] * pow(den, mod - 2, mod) % mod
        for k in range(n):
            res[k] = (res[k] + coef * Q[k]) % mod
    return res
