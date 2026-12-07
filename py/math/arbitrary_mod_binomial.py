"""
任意 mod の二項係数（n が巨大でもよい）

lucas(n, k, p)                 : nCk mod p（p は小さい素数）。Lucas の定理
                                 前計算なし版。1回 O(p + log_p n)
PrimePowerBinomial(p, q)       : nCk mod p^q。前計算 O(p^q)、クエリ O(log_p n)
ArbitraryModBinomial(m)        : nCk mod m（m は任意の正整数）
                                 前計算 O(Σ p^q)（m = Π p^q）、クエリ O(log n × 素因数の種類数)

  amb = ArbitraryModBinomial(m)
  amb.comb(n, k)                 # n は 10^18 でもよい

制約の目安: m の素因数分解に現れる p^q の最大値が 10^6〜10^7 程度まで（テーブルを持つため）。
m が大きな素数（998244353 など）で n < m のときは math/combination.py を使う。

使用例:
"""


def lucas(n, k, p):
    if k < 0 or k > n:
        return 0
    fact = [1] * p
    for i in range(1, p):
        fact[i] = fact[i - 1] * i % p
    res = 1
    while n:
        a = n % p
        b = k % p
        if b > a:
            return 0
        res = res * fact[a] % p * pow(fact[b] * fact[a - b] % p, p - 2, p) % p
        n //= p
        k //= p
    return res


class PrimePowerBinomial:
    """nCk mod p^q（p は素数）。一般化 Lucas（Granville）"""

    def __init__(self, p, q=1):
        self.p = p
        self.q = q
        M = self.M = p ** q
        # fac[i] = (i 以下の、p と互いに素な整数の積) mod M
        fac = [1] * M
        for i in range(1, M):
            fac[i] = fac[i - 1] * i % M if i % p else fac[i - 1]
        ifac = [1] * M
        if M > 1:
            ifac[M - 1] = pow(fac[M - 1], -1, M)
            for i in range(M - 1, 0, -1):
                ifac[i - 1] = ifac[i] * i % M if i % p else ifac[i]
        self.fac = fac
        self.ifac = ifac
        # (p^q)!_p ≡ -1。ただし p = 2, q >= 3 のときだけ +1
        self.delta = 1 if (p == 2 and q >= 3) else M - 1

    def comb(self, n, k):
        if k < 0 or k > n:
            return 0
        p = self.p
        q = self.q
        M = self.M
        fac = self.fac
        ifac = self.ifac
        r = n - k
        res = 1
        e0 = 0   # nCk を割り切る p の指数
        eq = 0
        i = 0
        while n:
            res = res * fac[n % M] % M * ifac[k % M] % M * ifac[r % M] % M
            n //= p
            k //= p
            r //= p
            eps = n - k - r
            e0 += eps
            if e0 >= q:
                return 0
            i += 1
            if i >= q:
                eq += eps
        if eq & 1:
            res = res * self.delta % M
        return res * pow(p, e0, M) % M


class ArbitraryModBinomial:
    """nCk mod m（m は任意）。素数冪ごとに求めて CRT で復元する"""

    def __init__(self, m):
        self.mod = m
        self.parts = []
        x = m
        p = 2
        while p * p <= x:
            if x % p == 0:
                q = 0
                while x % p == 0:
                    x //= p
                    q += 1
                self.parts.append(PrimePowerBinomial(p, q))
            p += 1
        if x > 1:
            self.parts.append(PrimePowerBinomial(x, 1))
        # CRT の係数: coef[i] ≡ 1 (mod M_i), ≡ 0 (mod M_j) (j != i)
        self.coef = []
        for part in self.parts:
            rest = m // part.M
            self.coef.append(rest * pow(rest, -1, part.M) % m)

    def comb(self, n, k):
        if k < 0 or k > n:
            return 0
        m = self.mod
        if m == 1:
            return 0
        res = 0
        for part, c in zip(self.parts, self.coef):
            res += part.comb(n, k) * c
        return res % m
