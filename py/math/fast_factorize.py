"""
高速素数判定・素因数分解（Miller-Rabin + Pollard's rho）
n < 2^64（10^18 を含む）で決定的に正しい。

is_prime(n)        : 素数判定                         O(log^2 N) 程度
factorize(n)       : 素因数を重複込みで昇順に返す     期待 O(N^{1/4})
                     factorize(360) == [2, 2, 2, 3, 3, 5]
factorize_pairs(n) : [(素因数, 指数), ...]
divisors(n)        : 約数を昇順で返す

使用例:
"""
from math import gcd

_SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
# n < 2^64 ならこの 7 個の底で決定的
_MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in _SMALL_PRIMES:
        if n % p == 0:
            return n == p
    if n < 1369:  # 37^2
        return True
    d = n - 1
    s = 0
    while d % 2 == 0:
        d >>= 1
        s += 1
    for a in _MR_BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _find_factor(n):
    """合成数 n の非自明な約数を1つ返す（Brent 版 Pollard's rho）"""
    if n % 2 == 0:
        return 2
    m = 128
    c = 0
    while True:
        c += 1
        y = 2
        r = 1
        q = 1
        g = 1
        x = ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = gcd(q, n)
                k += m
            r *= 2
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if g != n:
            return g


def factorize(n):
    res = []
    for p in _SMALL_PRIMES:
        while n % p == 0:
            n //= p
            res.append(p)
    stack = [n] if n > 1 else []
    while stack:
        v = stack.pop()
        if is_prime(v):
            res.append(v)
            continue
        d = _find_factor(v)
        stack.append(d)
        stack.append(v // d)
    res.sort()
    return res


def factorize_pairs(n):
    res = []
    for p in factorize(n):
        if res and res[-1][0] == p:
            res[-1][1] += 1
        else:
            res.append([p, 1])
    return [(p, e) for p, e in res]


def divisors(n):
    res = [1]
    for p, e in factorize_pairs(n):
        m = len(res)
        q = 1
        for _ in range(e):
            q *= p
            for i in range(m):
                res.append(res[i] * q)
    res.sort()
    return res
