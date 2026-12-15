"""
高速ゼータ変換・高速メビウス変換
すべて配列をその場で書き換える（戻り値も同じ配列）。mod を省略すると mod を取らない。

■ 部分集合・上位集合（配列長 2^n、添字 = 集合のビット表現）  O(n 2^n)
subset_zeta(f, mod)       # g[S] = Σ_{T ⊆ S} f[T]
subset_mobius(g, mod)     # その逆変換
superset_zeta(f, mod)     # g[S] = Σ_{T ⊇ S} f[T]
superset_mobius(g, mod)   # その逆変換
  和の代わりに max / min を集めたいときは、内側の += を書き換えて使う。

■ 約数・倍数（配列長 N+1、添字 1..N を使う。f[0] は触らない）  O(N log log N)
divisor_zeta(f, mod)      # g[n] = Σ_{d | n} f[d]
divisor_mobius(g, mod)    # その逆変換
multiple_zeta(f, mod)     # g[n] = Σ_{n | m, m <= N} f[m]
multiple_mobius(g, mod)   # その逆変換

■ 応用
gcd_convolution(a, b, mod)  # c[k] = Σ_{gcd(i,j)=k} a[i]*b[j]   O(N log log N)
lcm_convolution(a, b, mod)  # c[k] = Σ_{lcm(i,j)=k} a[i]*b[j]  （k <= N の範囲のみ）
  ビット演算の畳み込み（and / or / xor）は bitwise_convolution.py

使用例:
ABC172-D Sum of Divisors https://atcoder.jp/contests/abc172/submissions/81498905
約数系ゼータ変換を用いた約数の個数のリスト作成（リストの全要素を1→nを割り切る数をそれぞれで数えると約数の個数に）
ABC304-F Shift Table https://atcoder.jp/contests/abc304/submissions/81502303
約数系メビウス変換（周期の長さがN→重複しているものを除いて、最短周期がNのものに変換）
ABC177-E Coprime https://atcoder.jp/contests/abc177/submissions/81499020
倍数系ゼータ変換を用いた倍数の個数のリスト作成
ABC162-E Sum of gcd of Tuples (Hard) https://atcoder.jp/contests/abc162/submissions/81498794
倍数系メビウス変換（すべてがdの倍数→すべてがちょうどd）

ABC206-E Devide Both
https://atcoder.jp/contests/abc206/submissions/81501235
(1) 倍数系メビウス変換（dの倍数→ちょうどd）
https://atcoder.jp/contests/abc206/submissions/81501194
(2) divisor_mobiusを用いたメビウス関数の作成とdivisor_zetaを用いた約数系包除原理
https://atcoder.jp/contests/abc206/submissions/81501380
(3) gcd畳み込み
"""


def subset_zeta(f, mod=None):
    n = len(f)
    i = 1
    while i < n:
        for s in range(n):
            if s & i:
                f[s] += f[s ^ i]
        i <<= 1
    if mod is not None:
        for s in range(n):
            f[s] %= mod
    return f


def subset_mobius(f, mod=None):
    n = len(f)
    i = 1
    while i < n:
        for s in range(n):
            if s & i:
                f[s] -= f[s ^ i]
        i <<= 1
    if mod is not None:
        for s in range(n):
            f[s] %= mod
    return f


def superset_zeta(f, mod=None):
    n = len(f)
    i = 1
    while i < n:
        for s in range(n):
            if s & i:
                f[s ^ i] += f[s]
        i <<= 1
    if mod is not None:
        for s in range(n):
            f[s] %= mod
    return f


def superset_mobius(f, mod=None):
    n = len(f)
    i = 1
    while i < n:
        for s in range(n):
            if s & i:
                f[s ^ i] -= f[s]
        i <<= 1
    if mod is not None:
        for s in range(n):
            f[s] %= mod
    return f


def _primes(n):
    if n < 2:
        return []
    sieve = bytearray([1]) * (n + 1)
    sieve[0] = sieve[1] = 0
    i = 2
    while i * i <= n:
        if sieve[i]:
            sieve[i * i::i] = bytes(len(range(i * i, n + 1, i)))
        i += 1
    return [i for i in range(2, n + 1) if sieve[i]]


def divisor_zeta(f, mod=None):
    n = len(f) - 1
    for p in _primes(n):
        for k in range(1, n // p + 1):
            f[k * p] += f[k]
    if mod is not None:
        for i in range(1, n + 1):
            f[i] %= mod
    return f


def divisor_mobius(f, mod=None):
    n = len(f) - 1
    for p in _primes(n):
        for k in range(n // p, 0, -1):
            f[k * p] -= f[k]
    if mod is not None:
        for i in range(1, n + 1):
            f[i] %= mod
    return f


def multiple_zeta(f, mod=None):
    n = len(f) - 1
    for p in _primes(n):
        for k in range(n // p, 0, -1):
            f[k] += f[k * p]
    if mod is not None:
        for i in range(1, n + 1):
            f[i] %= mod
    return f


def multiple_mobius(f, mod=None):
    n = len(f) - 1
    for p in _primes(n):
        for k in range(1, n // p + 1):
            f[k] -= f[k * p]
    if mod is not None:
        for i in range(1, n + 1):
            f[i] %= mod
    return f


def gcd_convolution(a, b, mod=None):
    """c[k] = Σ_{gcd(i,j)=k} a[i]*b[j]  （添字 1..N。a, b は同じ長さ N+1）"""
    assert len(a) == len(b)
    fa = multiple_zeta(a[:], mod)
    fb = multiple_zeta(b[:], mod)
    for i in range(1, len(fa)):
        fa[i] *= fb[i]
        if mod is not None:
            fa[i] %= mod
    fa[0] = 0
    return multiple_mobius(fa, mod)


def lcm_convolution(a, b, mod=None):
    """c[k] = Σ_{lcm(i,j)=k} a[i]*b[j]  （添字 1..N。lcm が N を超える組は捨てる）"""
    assert len(a) == len(b)
    fa = divisor_zeta(a[:], mod)
    fb = divisor_zeta(b[:], mod)
    for i in range(1, len(fa)):
        fa[i] *= fb[i]
        if mod is not None:
            fa[i] %= mod
    fa[0] = 0
    return divisor_mobius(fa, mod)
