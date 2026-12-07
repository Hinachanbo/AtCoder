"""
Berlekamp-Massey: 数列の先頭の項から、それを満たす最短の線形漸化式を推定する  O(N^2)

berlekamp_massey(s, mod)
    s[i] = c[0]*s[i-1] + c[1]*s[i-2] + ... + c[d-1]*s[i-d]  （i >= d）
    を満たす最短の c を返す。mod は素数。
    真の漸化式が d 項なら、先頭 2d 項以上を与えれば正しく復元できる。

guess_nth_term(s, n, mod)
    先頭の項 s から漸化式を推定し、第 n 項（0-indexed）を返す。O(N^2 + d^2 log n)
    「小さい入力を愚直に求めて、大きい n の答えを当てる」ときに使う。
    d が大きい（数千〜）ときは bostan_mori.py の linear_recurrence(s, c, n) を使うとよい。

使用例:
"""


def berlekamp_massey(s, mod=998244353):
    # C(x) = 1 + C[1] x + ... : Σ_i C[i] * s[n-i] = 0 を満たす多項式
    C = [1]
    B = [1]
    L = 0
    m = 1
    b = 1
    for n in range(len(s)):
        d = 0
        for i in range(L + 1):
            d += C[i] * s[n - i]
        d %= mod
        if d == 0:
            m += 1
            continue
        coef = d * pow(b, mod - 2, mod) % mod
        if 2 * L <= n:
            T = C[:]
            need = max(len(B) + m, n + 2 - L)
            if len(C) < need:
                C.extend([0] * (need - len(C)))
            for i in range(len(B)):
                C[i + m] = (C[i + m] - coef * B[i]) % mod
            L = n + 1 - L
            B = T
            b = d
            m = 1
        else:
            if len(C) < len(B) + m:
                C.extend([0] * (len(B) + m - len(C)))
            for i in range(len(B)):
                C[i + m] = (C[i + m] - coef * B[i]) % mod
            m += 1
    return [(-C[i]) % mod for i in range(1, L + 1)]


def guess_nth_term(s, n, mod=998244353):
    if n < len(s):
        return s[n] % mod
    c = berlekamp_massey(s, mod)
    d = len(c)
    if d == 0:
        return 0
    # Bostan-Mori（愚直乗算）: [x^n] P/Q,  Q = 1 - Σ c[j] x^(j+1)
    q = [1] + [(-x) % mod for x in c]
    p = [0] * d
    for i in range(d):
        si = s[i] % mod
        for j in range(d - i):
            p[i + j] += si * q[j]
    p = [x % mod for x in p]
    while n > 0:
        dq = len(q)
        qm = [(-q[i]) % mod if i & 1 else q[i] for i in range(dq)]
        u = [0] * (len(p) + dq - 1)
        for i in range(len(p)):
            pi = p[i]
            for j in range(dq):
                u[i + j] += pi * qm[j]
        v = [0] * (2 * dq - 1)
        for i in range(dq):
            qi = q[i]
            for j in range(dq):
                v[i + j] += qi * qm[j]
        p = [x % mod for x in u[n & 1::2]]
        q = [x % mod for x in v[::2]]
        n >>= 1
    return p[0] * pow(q[0], mod - 2, mod) % mod
