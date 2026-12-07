"""
ワイルドカード付きパターンマッチング（NTT 内蔵）
s（長さ N）と t（長さ M）の両方に「任意の1文字と一致するワイルドカード」を含めてよい。

wildcard_matching(s, t, wildcard="?")
    長さ N - M + 1 のリスト res を返す。res[i] = s[i:i+M] と t が一致するか（True / False）
    N < M なら空リスト。 O((N + M) log(N + M))（畳み込み 3 回）
    s, t は文字列でも、ハッシュ可能な値のリストでもよい。

仕組み: 文字に乱数（非零）、ワイルドカードに 0 を割り当てると
        Σ_j s[i+j] * t[j] * (s[i+j] - t[j])^2 = 0  ⇔  一致（mod 998244353 の乱択。誤判定確率は 約 N / 10^9）

使用例:
"""
import random

MOD = 998244353


def _prepare():
    cnt2 = 23
    e = pow(3, (MOD - 1) >> cnt2, MOD)
    ie = pow(e, MOD - 2, MOD)
    es = [0] * (cnt2 - 1)
    ies = [0] * (cnt2 - 1)
    for i in range(cnt2, 1, -1):
        es[i - 2] = e
        ies[i - 2] = ie
        e = e * e % MOD
        ie = ie * ie % MOD
    sum_e = [0] * (cnt2 - 1)
    sum_ie = [0] * (cnt2 - 1)
    now = 1
    inow = 1
    for i in range(cnt2 - 1):
        sum_e[i] = es[i] * now % MOD
        sum_ie[i] = ies[i] * inow % MOD
        now = now * ies[i] % MOD
        inow = inow * es[i] % MOD
    return sum_e, sum_ie


_SUM_E, _SUM_IE = _prepare()


def butterfly(a):
    """長さ 2^h のリスト a をその場で NTT する（出力はビット反転順、値は 0 以上 MOD 未満）"""
    n = len(a)
    h = (n - 1).bit_length()
    sum_e = _SUM_E
    lazy = 0
    for ph in range(1, h + 1):
        w = 1 << (ph - 1)
        p = 1 << (h - ph)
        if p == 1:
            # 最終段。ここで全要素を 0 以上 MOD 未満に戻す
            now = 1
            for s in range(w):
                i = s << 1
                l = a[i]
                r = a[i + 1] * now % MOD
                a[i] = (l + r) % MOD
                a[i + 1] = (l - r) % MOD
                now = now * sum_e[(~s & -~s).bit_length() - 1] % MOD
            break
        # 途中の段では和・差の mod を省く（絶対値は 1 段ごとに高々 MOD ずつ増える）
        for i in range(p):
            l = a[i]
            r = a[i + p]
            a[i] = l + r
            a[i + p] = l - r
        now = sum_e[0]
        for s in range(1, w):
            offset = s << (h - ph + 1)
            for i in range(offset, offset + p):
                l = a[i]
                r = a[i + p] * now % MOD
                a[i] = l + r
                a[i + p] = l - r
            now = now * sum_e[(~s & -~s).bit_length() - 1] % MOD
        lazy += 1
        if lazy == 5:
            # 絶対値が 6 * MOD 以下のうちに戻す（積が 64bit に収まるように）
            lazy = 0
            for i in range(n):
                a[i] %= MOD


def butterfly_inv(a):
    """butterfly の逆変換（1/n 倍はしない）"""
    n = len(a)
    h = (n - 1).bit_length()
    if h == 1:
        l = a[0]
        r = a[1]
        a[0] = (l + r) % MOD
        a[1] = (l - r) % MOD
        return
    sum_ie = _SUM_IE
    for ph in range(h, 0, -1):
        w = 1 << (ph - 1)
        p = 1 << (h - ph)
        if p == 1:
            inow = 1
            for s in range(w):
                i = s << 1
                l = a[i]
                r = a[i + 1]
                a[i] = l + r
                a[i + 1] = (l - r) * inow % MOD
                inow = inow * sum_ie[(~s & -~s).bit_length() - 1] % MOD
            continue
        for i in range(p):
            l = a[i]
            r = a[i + p]
            a[i] = (l + r) % MOD
            a[i + p] = (l - r) % MOD
        inow = sum_ie[0]
        for s in range(1, w):
            offset = s << (h - ph + 1)
            for i in range(offset, offset + p):
                l = a[i]
                r = a[i + p]
                a[i] = (l + r) % MOD
                a[i + p] = (l - r) * inow % MOD
            inow = inow * sum_ie[(~s & -~s).bit_length() - 1] % MOD


def convolution(a, b):
    n = len(a)
    m = len(b)
    if n == 0 or m == 0:
        return []
    if min(n, m) <= 40:
        if n < m:
            a, b = b, a
            n, m = m, n
        res = [0] * (n + m - 1)
        for j in range(m):
            bj = b[j]
            if bj == 0:
                continue
            for i in range(n):
                res[i + j] += a[i] * bj
        return [x % MOD for x in res]
    z = 1 << (n + m - 2).bit_length()
    fa = a + [0] * (z - n)
    butterfly(fa)
    if a is b:
        fb = fa
    else:
        fb = b + [0] * (z - m)
        butterfly(fb)
    for i in range(z):
        fa[i] = fa[i] * fb[i] % MOD
    butterfly_inv(fa)
    iz = pow(z, MOD - 2, MOD)
    return [fa[i] * iz % MOD for i in range(n + m - 1)]



def wildcard_matching(s, t, wildcard="?"):
    n = len(s)
    m = len(t)
    if n < m:
        return []
    if m == 0:
        return [True] * (n + 1)
    val = {}
    rnd = random.Random()
    for c in s:
        if c not in val:
            val[c] = rnd.randrange(1, MOD)
    for c in t:
        if c not in val:
            val[c] = rnd.randrange(1, MOD)
    val[wildcard] = 0
    a1 = [val[c] for c in s]
    b1 = [val[c] for c in reversed(t)]
    a2 = [x * x % MOD for x in a1]
    b2 = [x * x % MOD for x in b1]
    a3 = [a2[i] * a1[i] % MOD for i in range(n)]
    b3 = [b2[i] * b1[i] % MOD for i in range(m)]
    off = m - 1
    # Σ s^3 t - 2 s^2 t^2 + s t^3
    if m <= 40:
        c1 = convolution(a3, b1)
        c2 = convolution(a2, b2)
        c3 = convolution(a1, b3)
        return [(c1[i + off] - 2 * c2[i + off] + c3[i + off]) % MOD == 0 for i in range(n - m + 1)]
    # 必要なのは添字 m-1 .. n-1 だけなので、長さ z >= n の巡回畳み込みで足りる
    # （折り返しは添字 m-1 未満にしか入らない）。3 つの積は周波数領域で足してから 1 回だけ逆変換する
    z = 1 << (n - 1).bit_length()
    pad_a = [0] * (z - n)
    pad_b = [0] * (z - m)
    a1 += pad_a
    a2 += pad_a
    a3 += pad_a
    b1 += pad_b
    b2 += pad_b
    b3 += pad_b
    butterfly(a1)
    butterfly(a2)
    butterfly(a3)
    butterfly(b1)
    butterfly(b2)
    butterfly(b3)
    for i in range(z):
        a1[i] = (a3[i] * b1[i] - 2 * a2[i] * b2[i] + a1[i] * b3[i]) % MOD
    butterfly_inv(a1)
    return [a1[i] % MOD == 0 for i in range(off, n)]
