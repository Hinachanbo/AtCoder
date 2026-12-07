"""
整数まわりの小道具（浮動小数点の誤差で WA しないためのもの）

floor_div(a, b) / ceil_div(a, b) : 床・天井の割り算（b は負でもよい）
isqrt(n)                         : floor(√n)
is_square(n)                     : 平方数か
iroot(n, k)                      : floor(n^(1/k))   （n >= 0, k >= 1）
iroot_ceil(n, k)                 : ceil(n^(1/k))
ilog(n, b)                       : b^e <= n となる最大の e  （n >= 1, b >= 2）

bisect_int(ok, ng, pred)         : めぐる式二分探索。pred(ok) が True、pred(ng) が False のとき境界の ok 側を返す
ternary_search_int(f, lo, hi, minimize=True)
                                 : 整数区間 [lo, hi] 上の単峰関数（狭義に減って狭義に増える。最小値の台地は可）の
                                   (最小点, 最小値) を返す。 O(log(hi-lo)) 回の f 呼び出し
golden_section_search(f, lo, hi, minimize=True, iters=100)
                                 : 実数区間 [lo, hi] 上の単峰関数の (最小点, 最小値)。1反復につき f を1回だけ呼ぶ

stern_brocot_search(pred, limit) : 有理数の二分探索（Stern-Brocot 木）
                                   pred(p, q): 非負の有理数 p/q について単調（小さい側で True、大きい側で False。pred(0,1) は True）
                                   分子・分母がともに limit 以下の既約分数のうち
                                   「True となる最大の分数 (p, q)」と「False となる最小の分数 (p, q)」を返す。
                                   False が範囲内に無ければ後者は (1, 0)（= 無限大）。
                                   pred の呼び出しは O(log^2 limit) 回

使用例:
"""
import math


def floor_div(a, b):
    return a // b


def ceil_div(a, b):
    return -((-a) // b)


def isqrt(n):
    return math.isqrt(n)


def is_square(n):
    if n < 0:
        return False
    r = math.isqrt(n)
    return r * r == n


def iroot(n, k):
    """floor(n^(1/k))"""
    if n < 0 or k < 1:
        raise ValueError
    if n <= 1 or k == 1:
        return n
    if k == 2:
        return math.isqrt(n)
    if k >= n.bit_length():
        return 1
    # 上界 2^ceil(bit/k) から始める整数ニュートン法（単調に減って floor に止まる）
    x = 1 << -(-n.bit_length() // k)
    while True:
        y = ((k - 1) * x + n // x ** (k - 1)) // k
        if y >= x:
            return x
        x = y


def iroot_ceil(n, k):
    """ceil(n^(1/k))"""
    r = iroot(n, k)
    return r if r ** k == n else r + 1


def ilog(n, b):
    """b^e <= n となる最大の e"""
    if n < 1 or b < 2:
        raise ValueError
    e = 0
    p = b
    while p <= n:
        p *= b
        e += 1
    return e


def bisect_int(ok, ng, pred):
    while abs(ok - ng) > 1:
        mid = (ok + ng) // 2
        if pred(mid):
            ok = mid
        else:
            ng = mid
    return ok


def ternary_search_int(f, lo, hi, minimize=True):
    """整数区間 [lo, hi] の単峰関数の (最小点, 最小値)。minimize=False なら最大"""
    if not minimize:
        x, v = ternary_search_int(lambda t: -f(t), lo, hi)
        return x, -v
    # f(m) < f(m+1) となる最小の m を二分探索（差分の符号が単調）
    l = lo
    r = hi
    while l < r:
        m = (l + r) // 2
        if f(m) <= f(m + 1):
            r = m
        else:
            l = m + 1
    return l, f(l)


def golden_section_search(f, lo, hi, minimize=True, iters=100):
    """実数区間 [lo, hi] の単峰関数の (最小点, 最小値)。minimize=False なら最大"""
    sgn = 1 if minimize else -1
    phi = (math.sqrt(5) - 1) / 2
    a = lo
    b = hi
    c = b - (b - a) * phi
    d = a + (b - a) * phi
    fc = sgn * f(c)
    fd = sgn * f(d)
    for _ in range(iters):
        if fc < fd:
            b = d
            d = c
            fd = fc
            c = b - (b - a) * phi
            fc = sgn * f(c)
        else:
            a = c
            c = d
            fc = fd
            d = a + (b - a) * phi
            fd = sgn * f(d)
    x = (a + b) / 2
    return x, f(x)


def stern_brocot_search(pred, limit):
    """
    分子・分母が limit 以下の分数で、pred が True となる最大のもの lo と False となる最小のもの hi を返す。
    戻り値 ((lp, lq), (hp, hq))
    """
    lp, lq = 0, 1
    hp, hq = 1, 0
    while True:
        # lo を hi 方向へ: lo + k * hi が範囲内かつ True となる最大の k
        kmax = (limit - lp) // hp
        if hq:
            kmax = min(kmax, (limit - lq) // hq)
        a = 0
        b = kmax + 1
        while b - a > 1:
            m = (a + b) // 2
            if pred(lp + m * hp, lq + m * hq):
                a = m
            else:
                b = m
        moved = a
        lp += a * hp
        lq += a * hq
        # hi を lo 方向へ: hi + k * lo が範囲内かつ False となる最大の k
        kmax = (limit - hq) // lq
        if lp:
            kmax = min(kmax, (limit - hp) // lp)
        a = 0
        b = kmax + 1
        while b - a > 1:
            m = (a + b) // 2
            if pred(hp + m * lp, hq + m * lq):
                b = m
            else:
                a = m
        hp += a * lp
        hq += a * lq
        if moved == 0 and a == 0:
            return (lp, lq), (hp, hq)
