"""
素数まわり（篩・素因数分解・約数列挙）

primes_upto(n)            : n 以下の素数のリスト                 O(N log log N)
is_prime_table(n)         : 素数判定テーブル (bytearray)          O(N log log N)
spf_table(n)              : 最小素因数テーブル                    O(N log log N)
factorize_spf(x, spf)     : SPF を使った素因数分解                O(log x)
divisors_spf(x, spf)      : SPF を使った約数列挙（順不同）
is_prime(n)               : 試し割りの素数判定                    O(√N)
factorize(n)              : 試し割りの素因数分解 [(p, e), ...]    O(√N)
divisors(n)               : 約数列挙（昇順）                      O(√N)
divisors_from_factors(pf) : 素因数分解の結果から約数列挙（順不同）
euler_phi(n)              : オイラーの φ 関数                     O(√N)
euler_phi_table(n)        : φ のテーブル                          O(N log log N)
mobius_table(n)           : メビウス関数のテーブル                O(N log log N)
segment_sieve(l, r)       : [l, r) の素数のリスト                 O(√r + (r-l) log log r)

n が 10^12 を超える素因数分解・素数判定は math/fast_factorize.py（Pollard's rho）を使う。

使用例:
"""


def is_prime_table(n):
    """t[i] = 1 なら i は素数 (0 <= i <= n)"""
    t = bytearray([1]) * (n + 1)
    t[0] = 0
    if n >= 1:
        t[1] = 0
    i = 2
    while i * i <= n:
        if t[i]:
            t[i * i::i] = bytes(len(range(i * i, n + 1, i)))
        i += 1
    return t


def primes_upto(n):
    """n 以下の素数を昇順に返す"""
    if n < 2:
        return []
    t = is_prime_table(n)
    return [i for i in range(2, n + 1) if t[i]]


def spf_table(n):
    """spf[i] = i の最小素因数 (i >= 2)。spf[i] == i なら素数"""
    spf = list(range(n + 1))
    i = 2
    while i * i <= n:
        if spf[i] == i:
            for j in range(i * i, n + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    return spf


def factorize_spf(x, spf):
    """spf_table を使った素因数分解。[(素因数, 指数), ...] を素因数の昇順で返す"""
    res = []
    while x > 1:
        p = spf[x]
        e = 0
        while x % p == 0:
            x //= p
            e += 1
        res.append((p, e))
    return res


def divisors_from_factors(pf):
    """[(p, e), ...] から約数を全列挙する（順不同）"""
    res = [1]
    for p, e in pf:
        m = len(res)
        q = 1
        for _ in range(e):
            q *= p
            for i in range(m):
                res.append(res[i] * q)
    return res


def divisors_spf(x, spf):
    """spf_table を使った約数列挙（順不同）"""
    return divisors_from_factors(factorize_spf(x, spf))


def is_prime(n):
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def factorize(n):
    """試し割りの素因数分解。[(素因数, 指数), ...] を素因数の昇順で返す。n = 1 なら []"""
    res = []
    for p in (2, 3):
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            res.append((p, e))
    p = 5
    d = 2
    while p * p <= n:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            res.append((p, e))
        p += d
        d = 6 - d
    if n > 1:
        res.append((n, 1))
    return res


def divisors(n):
    """約数を昇順で返す"""
    lo = []
    hi = []
    i = 1
    while i * i <= n:
        if n % i == 0:
            lo.append(i)
            if i * i != n:
                hi.append(n // i)
        i += 1
    hi.reverse()
    return lo + hi


def euler_phi(n):
    """1 以上 n 以下で n と互いに素な整数の個数"""
    res = n
    p = 2
    while p * p <= n:
        if n % p == 0:
            while n % p == 0:
                n //= p
            res -= res // p
        p += 1
    if n > 1:
        res -= res // n
    return res


def euler_phi_table(n):
    """phi[i] = φ(i) (0 <= i <= n)"""
    phi = list(range(n + 1))
    for p in range(2, n + 1):
        if phi[p] == p:
            for j in range(p, n + 1, p):
                phi[j] -= phi[j] // p
    return phi


def mobius_table(n):
    """mu[i] = μ(i) (1 <= i <= n)。mu[0] = 0"""
    mu = [1] * (n + 1)
    mu[0] = 0
    is_p = bytearray([1]) * (n + 1)
    for p in range(2, n + 1):
        if is_p[p]:
            for j in range(p, n + 1, p):
                is_p[j] = 0
                mu[j] = -mu[j]
            for j in range(p * p, n + 1, p * p):
                mu[j] = 0
    return mu


def segment_sieve(l, r):
    """区間篩。[l, r) に含まれる素数を昇順で返す（r <= 10^12 程度、r - l <= 10^6〜10^7 程度）"""
    if l < 2:
        l = 2
    if r <= l:
        return []
    m = 1
    while m * m < r:
        m += 1
    small = is_prime_table(m)
    t = bytearray([1]) * (r - l)
    for p in range(2, m + 1):
        if small[p]:
            start = max(p * p, (l + p - 1) // p * p)
            if start < r:
                t[start - l::p] = bytes(len(range(start, r, p)))
    return [i + l for i in range(r - l) if t[i]]
