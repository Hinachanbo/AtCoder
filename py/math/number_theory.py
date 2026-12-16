"""
整数論の小物

ext_gcd(a, b)          : a*x + b*y = g = gcd(a, b) となる (g, x, y)           O(log)
mod_inv(a, m)          : a の mod m での逆元（m は素数でなくてよい。gcd(a, m) = 1 が必要）
crt(rs, ms)            : 中国剰余定理。x ≡ rs[i] (mod ms[i]) を満たす (x, lcm)。解なしは (0, 0)
floor_sum(n, m, a, b)  : Σ_{i=0}^{n-1} floor((a*i + b) / m)                   O(log)
quotient_ranges(n)     : floor(n / i) が等しい i の区間を列挙                 O(√N)
ceil_div(a, b)         : 切り上げ除算

使用例:
ABC230-E Fraction Floor Sum https://atcoder.jp/contests/abc230/submissions/81489139
ABC414-E Count A%B=C https://atcoder.jp/contests/abc414/submissions/81489312
quotinent_ranges
"""


def ext_gcd(a, b):
    """
    a*x + b*y = g を満たす (g, x, y) を返す。g = gcd(a, b) >= 0
    """
    x0, y0, x1, y1 = 1, 0, 0, 1
    while b:
        q = a // b
        a, b = b, a - q * b
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1
    if a < 0:
        return -a, -x0, -y0
    return a, x0, y0


def mod_inv(a, m):
    """
    a * x ≡ 1 (mod m) となる 0 <= x < m。存在しなければ ValueError
    （PyPy 3.8 以降なら pow(a, -1, m) でも同じ）
    """
    g, x, _ = ext_gcd(a % m, m)
    if g != 1:
        raise ValueError("inverse does not exist")
    return x % m


def crt(rs, ms):
    """
    x ≡ rs[i] (mod ms[i]) をすべて満たす x を求める（ms は互いに素でなくてよい）
    解があれば (x, M)  （M = lcm(ms)、0 <= x < M、解は x + kM 全体）
    解がなければ (0, 0)
    """
    r0, m0 = 0, 1
    for r1, m1 in zip(rs, ms):
        r1 %= m1
        if m0 < m1:
            r0, r1 = r1, r0
            m0, m1 = m1, m0
        if m0 % m1 == 0:
            if r0 % m1 != r1:
                return 0, 0
            continue
        g, im, _ = ext_gcd(m0, m1)
        if (r1 - r0) % g:
            return 0, 0
        u1 = m1 // g
        x = (r1 - r0) // g % u1 * im % u1
        r0 += x * m0
        m0 *= u1
        if r0 < 0:
            r0 += m0
    return r0, m0


def floor_sum(n, m, a, b):
    """
    Σ_{i=0}^{n-1} floor((a*i + b) / m)     (n >= 0, m >= 1。a, b は負でもよい)
    直線 y = (a*x + b) / m の下にある格子点の数え上げ
    """
    ans = 0
    if a < 0:
        a2 = a % m
        ans -= n * (n - 1) // 2 * ((a2 - a) // m)
        a = a2
    if b < 0:
        b2 = b % m
        ans -= n * ((b2 - b) // m)
        b = b2
    while True:
        if a >= m:
            ans += (n - 1) * n // 2 * (a // m)
            a %= m
        if b >= m:
            ans += n * (b // m)
            b %= m
        y_max = a * n + b
        if y_max < m:
            break
        n = y_max // m
        b = y_max % m
        m, a = a, m
    return ans


def quotient_ranges(n):
    """
    商列挙。floor(n / i) = q となる i の範囲 [l, r) を (l, r, q) で、l の昇順（q の降順）に返す。
    i は 1 以上 n 以下のみ（q = 0 は含まない）。要素数は約 2√N
      Σ_{i=1}^{n} floor(n / i) == sum((r - l) * q for l, r, q in quotient_ranges(n))
    """
    res = []
    l = 1
    while l <= n:
        q = n // l
        r = n // q + 1
        res.append((l, r, q))
        l = r
    return res


def ceil_div(a, b):
    """ceil(a / b)。負の数でも正しい"""
    return -(-a // b)
