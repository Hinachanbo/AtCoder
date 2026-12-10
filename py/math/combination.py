MOD = 998244353


class Combination:
    """
    二項係数（階乗テーブル）  mod は素数であること
    前計算 O(N)、各クエリ O(1)

    cmb = Combination(n)            # n 以下の階乗を前計算（mod は既定 998244353）
    cmb = Combination(n, 10**9 + 7)
    cmb.comb(n, k)                  # nCk   （範囲外の k は 0）
    cmb.perm(n, k)                  # nPk
    cmb.homo(n, k)                  # nHk = n種類から重複を許して k 個選ぶ = C(n+k-1, k)
    cmb.fact[i] / cmb.ifact[i]      # i! / (i!)^{-1}
    cmb.inv(i)                      # i^{-1}  (1 <= i <= n)
    cmb.catalan(n)                  # カタラン数 C(2n, n) / (n+1)   （2n まで前計算が必要）
    cmb.multinomial(ks)             # 多項係数 (Σks)! / Π(k!)
    cmb.extend(n)                   # テーブルを n まで伸ばす

    注意: n >= mod の階乗は 0 になるので正しく求まらない（その場合は Lucas の定理:
          math/arbitrary_mod_binomial.py）。

    使用例:
    fpsを組み合わせに帰着させて解く
    ABC171- F Strivore https://atcoder.jp/contests/abc171/submissions/81383885
    """

    def __init__(self, n, mod=MOD):
        self.mod = mod
        self.fact = [1]
        self.ifact = [1]
        self.extend(n)

    def extend(self, n):
        fact = self.fact
        ifact = self.ifact
        mod = self.mod
        m = len(fact) - 1
        if n <= m:
            return
        fact.extend([0] * (n - m))
        ifact.extend([0] * (n - m))
        for i in range(m + 1, n + 1):
            fact[i] = fact[i - 1] * i % mod
        ifact[n] = pow(fact[n], mod - 2, mod)
        for i in range(n, m + 1, -1):
            ifact[i - 1] = ifact[i] * i % mod

    def comb(self, n, k):
        if k < 0 or k > n:
            return 0
        return self.fact[n] * self.ifact[k] % self.mod * self.ifact[n - k] % self.mod

    def perm(self, n, k):
        if k < 0 or k > n:
            return 0
        return self.fact[n] * self.ifact[n - k] % self.mod

    def homo(self, n, k):
        if n == 0:
            return 1 if k == 0 else 0
        return self.comb(n + k - 1, k)

    def inv(self, i):
        return self.ifact[i] * self.fact[i - 1] % self.mod

    def catalan(self, n):
        return self.comb(2 * n, n) * self.inv(n + 1) % self.mod

    def multinomial(self, ks):
        mod = self.mod
        ifact = self.ifact
        s = 0
        res = 1
        for k in ks:
            if k < 0:
                return 0
            s += k
            res = res * ifact[k] % mod
        return res * self.fact[s] % mod


def comb_large_n(n, k, mod=MOD):
    """
    n が大きく k が小さいときの nCk mod p   O(k)
    （k < mod であること。n は 10^18 でもよい）
    """
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    num = den = 1
    for i in range(k):
        num = num * ((n - i) % mod) % mod
        den = den * (i + 1) % mod
    return num * pow(den, mod - 2, mod) % mod


def pascal_table(n, mod=None):
    """
    パスカルの三角形  c[i][j] = iCj  (0 <= j <= i <= n)   O(N^2)
    mod が素数でないとき・mod を取らないときに使う
    """
    c = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        ci = c[i]
        ci[0] = 1
        if i:
            pi = c[i - 1]
            if mod is None:
                for j in range(1, i + 1):
                    ci[j] = pi[j - 1] + pi[j]
            else:
                for j in range(1, i + 1):
                    ci[j] = (pi[j - 1] + pi[j]) % mod
    return c
