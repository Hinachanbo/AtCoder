"""
素数の個数 π(N)・素数の総和（Lucy DP）と、乗法的関数の和（min_25 篩の後半）

prime_count(n)            : n 以下の素数の個数   O(N^(3/4))  PyPy で N = 10^11 が約 0.5 秒
prime_sum(n, mod=None)    : n 以下の素数の総和
prime_count_table(n)      : (sq, small, large)
                            small[v] = π(v)      (0 <= v <= sq = floor(√n))
                            large[i] = π(n // i) (1 <= i <= sq)
prime_sum_table(n, mod=None) : 同じ形で素数の和

multiplicative_sum(n, f, prime_small, prime_large, mod=None)
    乗法的関数 F の和 Σ_{i=1..n} F(i) を求める（min_25 篩の後半）。
    f(p, e)     : F(p^e) を返す関数（p は素数、e >= 1）
    prime_small : prime_small[v] = Σ_{素数 p <= v} F(p)        (0 <= v <= sq)
    prime_large : prime_large[i] = Σ_{素数 p <= n // i} F(p)   (1 <= i <= sq)
    素数での和は、F(p) が p の多項式なら prime_count_table / prime_sum_table の結果を
    組み合わせて作る（下の例）。N = 10^10 程度まで。

  例: オイラーの φ 関数の和  （φ(p) = p - 1, φ(p^e) = p^e - p^(e-1)）
    sq, cs, cl = prime_count_table(n)
    _, ss, sl = prime_sum_table(n)
    ps = [ss[i] - cs[i] for i in range(sq + 1)]
    pl = [0] + [sl[i] - cl[i] for i in range(1, sq + 1)]
    ans = multiplicative_sum(n, lambda p, e: p ** e - p ** (e - 1), ps, pl)

使用例:
"""
from math import isqrt


def prime_count_table(n):
    sq = isqrt(n)
    small = list(range(-1, sq))          # small[v] = v - 1（2..v の個数）
    small[0] = 0
    large = [0] * (sq + 1)
    for i in range(1, sq + 1):
        large[i] = n // i - 1
    for p in range(2, sq + 1):
        if small[p] == small[p - 1]:
            continue
        pc = small[p - 1]
        q = p * p
        m = min(sq, n // q)
        # large[i] -= π'(n // (i*p)) - pc
        k = sq // p
        if k > m:
            k = m
        for i in range(1, k + 1):
            large[i] -= large[i * p] - pc
        np_ = n // p
        for i in range(k + 1, m + 1):
            large[i] -= small[np_ // i] - pc
        for v in range(sq, q - 1, -1):
            small[v] -= small[v // p] - pc
    return sq, small, large


def prime_count(n):
    if n < 2:
        return 0
    return prime_count_table(n)[2][1]


def prime_sum_table(n, mod=None):
    sq = isqrt(n)
    small = [v * (v + 1) // 2 - 1 for v in range(sq + 1)]
    small[0] = 0
    large = [0] * (sq + 1)
    for i in range(1, sq + 1):
        v = n // i
        large[i] = v * (v + 1) // 2 - 1
    # 素数判定用に個数も必要
    cnt = list(range(-1, sq))
    cnt[0] = 0
    for p in range(2, sq + 1):
        if cnt[p] == cnt[p - 1]:
            continue
        pc = cnt[p - 1]
        ps = small[p - 1]
        q = p * p
        m = min(sq, n // q)
        k = sq // p
        if k > m:
            k = m
        for i in range(1, k + 1):
            large[i] -= (large[i * p] - ps) * p
        np_ = n // p
        for i in range(k + 1, m + 1):
            large[i] -= (small[np_ // i] - ps) * p
        for v in range(sq, q - 1, -1):
            small[v] -= (small[v // p] - ps) * p
            cnt[v] -= cnt[v // p] - pc
    if mod is not None:
        small = [x % mod for x in small]
        large = [x % mod for x in large]
    return sq, small, large


def prime_sum(n, mod=None):
    if n < 2:
        return 0
    return prime_sum_table(n, mod)[2][1]


def multiplicative_sum(n, f, prime_small, prime_large, mod=None):
    """Σ_{i=1..n} F(i)（F は乗法的、F(p^e) = f(p, e)）"""
    if n < 1:
        return 0
    sq = isqrt(n)
    # S[v] = Σ F(i)  (2 <= i <= v, i の最小素因数が「いま見ている素数」以上)
    # 初期値は素数だけの和。素数を大きい方から加えていく
    small = list(prime_small)
    large = list(prime_large)
    # sq 以下の素数（prime_small は F の値なので使えない。自前で篩う）
    sieve = bytearray([1]) * (sq + 1)
    primes = []
    for i in range(2, sq + 1):
        if sieve[i]:
            primes.append(i)
            for j in range(i * i, sq + 1, i):
                sieve[j] = 0
    for p in reversed(primes):
        q = p * p
        fp_sum = prime_small[p]          # Σ_{素数 r <= p} F(r)
        # v = n // i の側（v >= q となる i）
        m = min(sq, n // q)
        for i in range(1, m + 1):
            v = n // i
            add = 0
            pe = p
            e = 1
            while pe * p <= v:
                w = v // pe
                sw = small[w] if w <= sq else large[n // w]
                add += f(p, e) * (sw - fp_sum) + f(p, e + 1)
                pe *= p
                e += 1
            large[i] += add
        for v in range(sq, q - 1, -1):
            add = 0
            pe = p
            e = 1
            while pe * p <= v:
                add += f(p, e) * (small[v // pe] - fp_sum) + f(p, e + 1)
                pe *= p
                e += 1
            small[v] += add
        if mod is not None:
            for i in range(1, m + 1):
                large[i] %= mod
            for v in range(q, sq + 1):
                small[v] %= mod
    res = (large[1] if sq >= 1 else 0) + 1
    return res % mod if mod is not None else res
