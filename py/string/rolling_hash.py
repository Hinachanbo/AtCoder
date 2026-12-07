import random

RH_MOD = (1 << 61) - 1
# 基数は実行ごとに乱数で決める（ハック対策）。全インスタンスで共通なので、別の文字列どうしでもハッシュを比較できる
RH_BASE = random.randrange(10 ** 9, RH_MOD - 1)


class RollingHash:
    """
    ローリングハッシュ（mod 2^61 - 1、基数は乱数）  0-indexed・半開区間
    構築 O(N)、部分文字列のハッシュ O(1)、LCP O(log N)

    rh = RollingHash(s)             # s は文字列 または 非負整数のリスト
    rh.get(l, r)                    # s[l:r] のハッシュ
    rh.all()                        # s 全体のハッシュ
    rh.lcp(i, j)                    # s[i:] と s[j:] の最長共通接頭辞の長さ
    rh.lcp(i, j, other)             # s[i:] と other の文字列[j:] の最長共通接頭辞の長さ
    RollingHash.concat(h1, h2, len2)  # ハッシュ h1 の文字列の後ろに ハッシュ h2・長さ len2 の文字列を繋げたハッシュ
    RollingHash.hash_of(t)          # 文字列 t 全体のハッシュ（テーブルを作らない）

    異なる文字列の RollingHash どうしでも get の値は比較できる。
    回文判定は 反転文字列の RollingHash を別に作って比較する。

    使用例:
    """

    # 累乗テーブル（全インスタンスで共有し、必要な分だけ伸ばす）
    pw = [1]

    def __init__(self, s):
        if isinstance(s, str):
            s = [ord(c) for c in s]
        n = len(s)
        self.n = n
        mod = RH_MOD
        base = RH_BASE
        h = [0] * (n + 1)
        v = 0
        for i in range(n):
            v = (v * base + s[i] + 1) % mod
            h[i + 1] = v
        self.h = h
        pw = RollingHash.pw
        v = pw[-1]
        for _ in range(n + 1 - len(pw)):
            v = v * base % mod
            pw.append(v)

    def get(self, l, r):
        return (self.h[r] - self.h[l] * RollingHash.pw[r - l]) % RH_MOD

    def all(self):
        return self.h[self.n]

    def lcp(self, i, j, other=None):
        if other is None:
            other = self
        h1 = self.h
        h2 = other.h
        pw = RollingHash.pw
        mod = RH_MOD
        ok = 0
        ng = min(self.n - i, other.n - j) + 1
        while ng - ok > 1:
            m = (ok + ng) >> 1
            if (h1[i + m] - h1[i] * pw[m]) % mod == (h2[j + m] - h2[j] * pw[m]) % mod:
                ok = m
            else:
                ng = m
        return ok

    @staticmethod
    def concat(h1, h2, len2):
        pw = RollingHash.pw
        if len2 < len(pw):
            p = pw[len2]
        else:
            p = pow(RH_BASE, len2, RH_MOD)
        return (h1 * p + h2) % RH_MOD

    @staticmethod
    def hash_of(t):
        if isinstance(t, str):
            t = [ord(c) for c in t]
        v = 0
        for x in t:
            v = (v * RH_BASE + x + 1) % RH_MOD
        return v
