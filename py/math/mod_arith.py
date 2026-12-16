"""
mod 上の離散対数・平方根・原始根

discrete_log(x, y, m) : x^k ≡ y (mod m) となる最小の k >= 0。無ければ -1     O(√m)
                        m は素数でなくてよい。0^0 = 1 とする
mod_sqrt(a, p)        : r^2 ≡ a (mod p) となる r。無ければ -1（p は素数）    O(log^2 p)
                        解は r と p - r の2つ（a = 0 のときは 0 のみ）
primitive_root(p)     : 素数 p の最小の原始根                                O(√p)（p-1 の素因数分解）
mod_order(a, m)       : a^k ≡ 1 (mod m) となる最小の k >= 1。無ければ -1     O(√m)

使用例:
"""
from math import gcd


def discrete_log(x, y, m):
    x %= m
    y %= m
    if m == 1 or y == 1:
        return 0
    # gcd(x, m) = 1 になるまで両辺を g で割っていく
    k = 1
    add = 0
    while True:
        g = gcd(x, m)
        if g == 1:
            break
        if y == k:
            return add
        if y % g:
            return -1
        y //= g
        m //= g
        add += 1
        k = k * (x // g) % m
    x %= m
    # k * x^t ≡ y (mod m), gcd(x, m) = 1 を baby-step giant-step で解く。t = p*n - q
    n = 1
    while n * n < m:
        n += 1
    baby = {}
    cur = y % m
    for q in range(n + 1):
        baby[cur] = q  # 同じ値なら大きい q を残す（t が最小になる）
        cur = cur * x % m
    xn = pow(x, n, m)
    cur = k % m
    for p in range(1, n + 1):
        cur = cur * xn % m
        if cur in baby:
            return p * n - baby[cur] + add
    return -1


def mod_sqrt(a, p):
    """Tonelli-Shanks"""
    a %= p
    if a == 0:
        return 0
    if p == 2:
        return a
    if pow(a, (p - 1) // 2, p) != 1:
        return -1
    if p % 4 == 3:
        return pow(a, (p + 1) // 4, p)
    # p - 1 = q * 2^s
    q = p - 1
    s = 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    c = pow(z, q, p)
    r = pow(a, (q + 1) // 2, p)
    t = pow(a, q, p)
    while t != 1:
        # t^(2^i) = 1 となる最小の i
        i = 0
        t2 = t
        while t2 != 1:
            t2 = t2 * t2 % p
            i += 1
        b = pow(c, 1 << (s - i - 1), p)
        r = r * b % p
        c = b * b % p
        t = t * c % p
        s = i
    return r


def _prime_factors(n):
    res = []
    p = 2
    while p * p <= n:
        if n % p == 0:
            res.append(p)
            while n % p == 0:
                n //= p
        p += 1
    if n > 1:
        res.append(n)
    return res


def primitive_root(p):
    if p == 2:
        return 1
    qs = _prime_factors(p - 1)
    g = 2
    while True:
        for q in qs:
            if pow(g, (p - 1) // q, p) == 1:
                break
        else:
            return g
        g += 1


def mod_order(a, m):
    """a の mod m での位数。gcd(a, m) != 1 なら -1"""
    a %= m
    if m == 1:
        return 1
    #gcdが1でないなら、逆元を持たない
    if gcd(a, m) != 1:
        return -1
    # φ(m) を求め、その約数のうち a^d = 1 となる最小の d まで削る
    phi = m
    for q in _prime_factors(m):
        # qhi(1-1/q)と同じ
        phi -= phi // q
    d = phi
    for q in _prime_factors(phi):
        #位数oはa^x = 1(mod m)になる最小の正整数x
        #aをかけ続けると、周期oで値が周回する
        #そのため、a^x = 1(mod m) ⇔ xはoの倍数
        #現在dはoがもつどの素数についても指数が大きいまたは等しい
        #そのため、xはoの倍数であることを確かめながらdを素因数で割り続ければよい
        while d % q == 0 and pow(a, d // q, m) == 1:
            d //= q
    return d
