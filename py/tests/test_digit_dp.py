import random
from _load import load

m = load("dp/digit_dp")
random.seed(9)


def digits(n, base, width=None):
    ds = []
    while n:
        ds.append(n % base)
        n //= base
    if not ds:
        ds = [0]
    if width is not None:
        ds += [0] * (width - len(ds))
    return ds[::-1]


def brute(n, init, trans, accept, base, leading_zero):
    if n < 0:
        return 0
    L = len(digits(n, base))
    res = 0
    for v in range(n + 1):
        ds = digits(v, base, L)
        st = init
        started = not leading_zero
        for x in ds:
            if not started and x == 0:
                continue
            started = True
            st = trans(st, x)
            if st is None:
                break
        if st is not None and accept(st):
            res += 1
    return res


def brute_max(n, init, trans, accept, base, width, leading_zero):
    if n < 0:
        return None
    L = len(digits(n, base, width))
    best = None
    for v in range(n + 1):
        ds = digits(v, base, L)
        st = init
        val = 0
        started = not leading_zero
        for i, x in enumerate(ds):
            if not started and x == 0:
                continue
            started = True
            r = trans(st, x, L - 1 - i)
            if r is None:
                st = None
                break
            st, g = r
            val += g
        if st is not None and accept(st):
            if best is None or val > best:
                best = val
    return best


for it in range(120):
    base = random.choice([2, 3, 10, 10, 16])
    n = random.randint(-1, 1500)
    K = random.randint(1, 4)
    ban = random.randrange(base + 1)
    kind = random.randrange(3)
    if kind == 0:
        init = 0
        trans = lambda s, x: None if x == ban else (s + x) % K
        tgt = random.randrange(K)
        accept = lambda s: s == tgt
    elif kind == 1:
        # 0 の桁の個数（leading zero の扱いで答えが変わる）
        init = 0
        trans = lambda s, x: s + (x == 0)
        tgt = random.randrange(3)
        accept = lambda s: s == tgt
    else:
        # 複数状態: (直前の桁, 桁和 mod K)。隣り合う桁が等しいものは不可
        init = (-1, 0)
        trans = lambda s, x: None if s[0] == x else (x, (s[1] + x) % K)
        accept = lambda s: s[1] == 0
    lz = random.choice([False, True])
    mod = random.choice([None, 7, 998244353])
    exp = brute(n, init, trans, accept, base, lz)
    got = m.digit_dp(n, init, trans, accept, base=base, mod=mod, leading_zero=lz)
    assert got == (exp % mod if mod else exp), (n, base, kind, lz, got, exp)
    # count_range（leading_zero=True なら桁数に依らないので区間の差が取れる）
    l = random.randint(0, max(n, 0))
    r = random.randint(l - 1, max(n, 0))
    cnt = 0
    for v in range(l, r + 1):
        st = init
        for x in (digits(v, base) if v else []):
            st = trans(st, x)
            if st is None:
                break
        if st is not None and accept(st):
            cnt += 1
    got = m.count_range(l, r, init, trans, accept, base=base, mod=mod, leading_zero=True)
    assert got == (cnt % mod if mod else cnt)

for it in range(120):
    base = random.choice([2, 3, 10, 10])
    n = random.randint(-1, 1200)
    K = random.randint(1, 4)
    ban = random.randrange(base + 1)
    coef = [random.randint(-5, 5) for _ in range(40)]
    trans = lambda s, x, pos: None if (x == ban and pos % 2 == 0) else ((s + x) % K, coef[pos] * x + (s == 0))
    tgt = random.randrange(K)
    accept = lambda s: s == tgt
    lz = random.choice([False, True])
    width = random.choice([None, None, 0, 5, 14])
    exp = brute_max(n, 0, trans, accept, base, width, lz)
    got = m.digit_dp_max(n, 0, trans, accept, base=base, width=width, leading_zero=lz)
    assert got == exp, (n, base, width, lz, got, exp)
print("ok")
