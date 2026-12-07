"""
ビット演算の畳み込み（配列長は 2^n で a, b 同じ長さ）
mod を省略すると mod を取らない整数のまま計算する。
xor_convolution に mod を渡すときは奇素数であること（2^n の逆元をフェルマーの小定理で求める）。

xor_convolution(a, b, mod)     # c[k] = Σ_{i ^ j = k} a[i]*b[j]     O(n 2^n)
and_convolution(a, b, mod)     # c[k] = Σ_{i & j = k} a[i]*b[j]     O(n 2^n)
or_convolution(a, b, mod)      # c[k] = Σ_{i | j = k} a[i]*b[j]     O(n 2^n)
subset_convolution(a, b, mod)  # c[S] = Σ_{T ⊆ S} a[T]*b[S \\ T]    O(n^2 2^n)
                               # （i | j = k かつ i & j = 0 の組だけを足す）

walsh_hadamard(a, mod)         # アダマール変換（その場）。2回かけると 2^n 倍になる

使用例:
"""


def walsh_hadamard(a, mod=None):
    n = len(a)
    h = 1
    while h < n:
        for s in range(0, n, 2 * h):
            for i in range(s, s + h):
                x = a[i]
                y = a[i + h]
                a[i] = x + y
                a[i + h] = x - y
        if mod is not None:
            for i in range(n):
                a[i] %= mod
        h <<= 1
    if mod is not None and n == 1:
        a[0] %= mod
    return a


def xor_convolution(a, b, mod=None):
    n = len(a)
    assert n == len(b) and n & (n - 1) == 0
    fa = walsh_hadamard(a[:], mod)
    fb = walsh_hadamard(b[:], mod)
    if mod is None:
        for i in range(n):
            fa[i] *= fb[i]
        walsh_hadamard(fa)
        return [x // n for x in fa]
    for i in range(n):
        fa[i] = fa[i] * fb[i] % mod
    walsh_hadamard(fa, mod)
    inv = pow(n, mod - 2, mod)  # mod は奇素数
    return [x * inv % mod for x in fa]


def and_convolution(a, b, mod=None):
    n = len(a)
    assert n == len(b) and n & (n - 1) == 0
    fa = a[:]
    fb = b[:]
    # 上位集合のゼータ変換
    i = 1
    while i < n:
        for s in range(n):
            if s & i:
                fa[s ^ i] += fa[s]
                fb[s ^ i] += fb[s]
        i <<= 1
    if mod is None:
        for s in range(n):
            fa[s] *= fb[s]
    else:
        for s in range(n):
            fa[s] = (fa[s] % mod) * (fb[s] % mod) % mod
    i = 1
    while i < n:
        for s in range(n):
            if s & i:
                fa[s ^ i] -= fa[s]
        i <<= 1
    if mod is not None:
        for s in range(n):
            fa[s] %= mod
    return fa


def or_convolution(a, b, mod=None):
    n = len(a)
    assert n == len(b) and n & (n - 1) == 0
    fa = a[:]
    fb = b[:]
    # 部分集合のゼータ変換
    i = 1
    while i < n:
        for s in range(n):
            if s & i:
                fa[s] += fa[s ^ i]
                fb[s] += fb[s ^ i]
        i <<= 1
    if mod is None:
        for s in range(n):
            fa[s] *= fb[s]
    else:
        for s in range(n):
            fa[s] = (fa[s] % mod) * (fb[s] % mod) % mod
    i = 1
    while i < n:
        for s in range(n):
            if s & i:
                fa[s] -= fa[s ^ i]
        i <<= 1
    if mod is not None:
        for s in range(n):
            fa[s] %= mod
    return fa


def subset_convolution(a, b, mod=None):
    size = len(a)
    assert size == len(b) and size & (size - 1) == 0
    n = size.bit_length() - 1
    pc = [0] * size
    for s in range(1, size):
        pc[s] = pc[s >> 1] + (s & 1)
    # fa[r][S] = (|S| == r なら a[S]、そうでなければ 0) をそれぞれゼータ変換
    fa = [[0] * size for _ in range(n + 1)]
    fb = [[0] * size for _ in range(n + 1)]
    for s in range(size):
        fa[pc[s]][s] = a[s]
        fb[pc[s]][s] = b[s]
    for f in fa + fb:
        i = 1
        while i < size:
            for s in range(size):
                if s & i:
                    f[s] += f[s ^ i]
            i <<= 1
        if mod is not None:
            for s in range(size):
                f[s] %= mod
    # ランクについて多項式として掛ける
    fc = [[0] * size for _ in range(n + 1)]
    for i in range(n + 1):
        fi = fa[i]
        for j in range(n + 1 - i):
            fj = fb[j]
            fk = fc[i + j]
            for s in range(size):
                fk[s] += fi[s] * fj[s]
    res = [0] * size
    for r in range(n + 1):
        f = fc[r]
        if mod is not None:
            for s in range(size):
                f[s] %= mod
        i = 1
        while i < size:
            for s in range(size):
                if s & i:
                    f[s] -= f[s ^ i]
            i <<= 1
        for s in range(size):
            if pc[s] == r:
                res[s] = f[s] if mod is None else f[s] % mod
    return res
