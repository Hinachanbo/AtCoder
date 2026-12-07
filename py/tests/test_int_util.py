import random
import math
from fractions import Fraction
from _load import load

m = load("math/int_util")
random.seed(3)

for a in range(-30, 31):
    for b in list(range(-7, 0)) + list(range(1, 8)):
        assert m.floor_div(a, b) == math.floor(Fraction(a, b))
        assert m.ceil_div(a, b) == math.ceil(Fraction(a, b))
for n in range(0, 3000):
    r = m.isqrt(n)
    assert r * r <= n < (r + 1) ** 2
    assert m.is_square(n) == (r * r == n)
assert not m.is_square(-4)


def check_root(n, k):
    r = m.iroot(n, k)
    assert r ** k <= n < (r + 1) ** k, (n, k, r)
    c = m.iroot_ceil(n, k)
    assert (c - 1) ** k < n <= c ** k or (n == 0 and c == 0), (n, k, c)


for n in range(0, 600):
    for k in range(1, 12):
        check_root(n, k)
for _ in range(20000):
    k = random.randint(1, 70)
    if random.random() < 0.5:
        base = random.randint(1, 10 ** random.randint(1, 9))
        n = base ** k + random.randint(-2, 2)
        if n < 0:
            n = 0
    else:
        n = random.randint(0, 10 ** random.randint(1, 40))
    check_root(n, k)
assert m.iroot(10 ** 18, 2) == 10 ** 9 and m.iroot(10 ** 18 - 1, 3) == 999999 and m.iroot(2 ** 64 - 1, 64) == 1
for n in range(1, 500):
    for b in range(2, 8):
        e = m.ilog(n, b)
        assert b ** e <= n < b ** (e + 1)

for _ in range(2000):
    t = random.randint(-50, 50)
    assert m.bisect_int(-100, 100, lambda x: x <= t) == t
    assert m.bisect_int(100, -100, lambda x: x >= t) == t

# 三分探索（整数）
for _ in range(3000):
    lo = random.randint(-30, 30)
    hi = lo + random.randint(0, 40)
    c = random.randint(lo - 10, hi + 10)
    typ = random.randint(0, 2)
    if typ == 0:
        f = lambda x: (x - c) ** 2
    elif typ == 1:
        f = lambda x: abs(2 * x - 2 * c - 1)      # 最小値が2点
    else:
        w = random.randint(0, 5)
        f = lambda x: max(0, abs(x - c) - w)       # 最小値の台地
    x, v = m.ternary_search_int(f, lo, hi)
    assert lo <= x <= hi and v == f(x) == min(f(t) for t in range(lo, hi + 1))
    g = lambda x: -f(x)
    x, v = m.ternary_search_int(g, lo, hi, minimize=False)
    assert v == g(x) == max(g(t) for t in range(lo, hi + 1))
# 呼び出し回数
cnt = [0]


def h(x):
    cnt[0] += 1
    return (x - 123456789) ** 2


assert m.ternary_search_int(h, 0, 10 ** 18)[0] == 123456789 and cnt[0] < 150

for _ in range(300):
    c = random.uniform(-5, 5)
    x, v = m.golden_section_search(lambda t: (t - c) ** 2 + 1, -10, 10)
    assert abs(x - c) < 1e-6 and abs(v - 1) < 1e-9
    x, v = m.golden_section_search(lambda t: -abs(t - c), -10, 10, minimize=False)
    assert abs(x - c) < 1e-6

# Stern-Brocot
for _ in range(1500):
    limit = random.randint(1, 30)
    typ = random.random()
    if typ < 0.6:
        t = Fraction(random.randint(0, 40), random.randint(1, 40))
        strict = random.random() < 0.5
        pred = (lambda p, q: Fraction(p, q) < t) if strict else (lambda p, q: Fraction(p, q) <= t)
        if strict and t == 0:
            continue
    elif typ < 0.8:
        r = random.randint(1, 50)
        pred = lambda p, q: p * p <= r * q * q          # p/q <= √r
    else:
        pred = lambda p, q: True
    fr = set()
    for q in range(1, limit + 1):
        for p in range(0, limit + 1):
            fr.add(Fraction(p, q))
    tr = [x for x in fr if pred(x.numerator, x.denominator)]
    fa = [x for x in fr if not pred(x.numerator, x.denominator)]
    (lp, lq), (hp, hq) = m.stern_brocot_search(pred, limit)
    best = max(tr)
    assert (lp, lq) == (best.numerator, best.denominator)
    if fa:
        w = min(fa)
        assert (hp, hq) == (w.numerator, w.denominator)
    else:
        assert (hp, hq) == (1, 0)
# 呼び出し回数（大きい limit）
cnt = [0]


def pr(p, q):
    cnt[0] += 1
    return 7 * p * p <= 3 * q * q * 5


(lp, lq), (hp, hq) = m.stern_brocot_search(pr, 10 ** 18)
assert cnt[0] < 20000 and 7 * lp * lp <= 15 * lq * lq and 7 * hp * hp > 15 * hq * hq
assert hp * lq - lp * hq == 1 and max(lp, lq, hp, hq) <= 10 ** 18
print("ok")
