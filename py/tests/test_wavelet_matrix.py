import random
from _load import load

m = load("ds/wavelet_matrix")
random.seed(5)

for case in range(400):
    n = random.randrange(1, 30) if case % 8 else random.randrange(30, 200)
    w = random.choice([1, 2, 8, 100, 10**9])
    a = [random.randrange(w) for _ in range(n)]
    ws = random.random() < 0.6
    wm = m.WaveletMatrix(a, with_sum=ws)
    assert [wm.access(i) for i in range(n)] == a
    for _ in range(40):
        l = random.randrange(n + 1)
        r = random.randrange(n + 1)
        if l > r:
            l, r = r, l
        s = sorted(a[l:r])
        x = random.choice(a + [0, w, w + 5, -1, random.randrange(w + 1)])
        y = random.choice(a + [0, w, w + 5, -1, random.randrange(w + 1)])
        assert wm.rank(l, r, x) == s.count(x)
        assert wm.count_less(l, r, x) == sum(1 for v in s if v < x)
        assert wm.range_freq(l, r, x, y) == sum(1 for v in s if x <= v < y)
        lt = [v for v in s if v < x]
        ge = [v for v in s if v >= x]
        assert wm.prev_value(l, r, x) == (lt[-1] if lt else None)
        assert wm.next_value(l, r, x) == (ge[0] if ge else None)
        if s:
            k = random.randrange(len(s))
            assert wm.kth_smallest(l, r, k) == s[k]
            assert wm.kth_largest(l, r, k) == s[-1 - k]
        if ws:
            k = random.randrange(-1, len(s) + 2)
            kk = max(0, min(k, len(s)))
            assert wm.sum_smallest(l, r, k) == sum(s[:kk])
            assert wm.sum_largest(l, r, k) == sum(s[len(s) - kk:])
            assert wm.sum_less(l, r, x) == sum(lt)
            assert wm.range_sum(l, r, x, y) == sum(v for v in s if x <= v < y)
# 全要素 0
wm = m.WaveletMatrix([0, 0, 0], with_sum=True)
assert wm.kth_smallest(0, 3, 2) == 0 and wm.count_less(0, 3, 1) == 3 and wm.sum_smallest(0, 3, 3) == 0
# 負数・巨大な値（内部で座標圧縮される）
for case in range(200):
    n = random.randrange(1, 60)
    w = random.choice([2, 10, 10**18])
    a = [random.randrange(-w, w + 1) for _ in range(n)]
    wm = m.WaveletMatrix(a, with_sum=True)
    assert [wm.access(i) for i in range(n)] == a
    for _ in range(40):
        l = random.randrange(n + 1)
        r = random.randrange(n + 1)
        if l > r:
            l, r = r, l
        s = sorted(a[l:r])
        x = random.choice(a + [-w - 3, w + 3, random.randrange(-w, w + 1)])
        y = random.choice(a + [-w - 3, w + 3, random.randrange(-w, w + 1)])
        assert wm.count_less(l, r, x) == sum(v < x for v in s)
        assert wm.range_freq(l, r, x, y) == sum(x <= v < y for v in s)
        assert wm.rank(l, r, x) == s.count(x)
        assert wm.sum_less(l, r, x) == sum(v for v in s if v < x)
        assert wm.range_sum(l, r, x, y) == sum(v for v in s if x <= v < y)
        lt = [v for v in s if v < x]
        ge = [v for v in s if v >= x]
        assert wm.prev_value(l, r, x) == (lt[-1] if lt else None)
        assert wm.next_value(l, r, x) == (ge[0] if ge else None)
        if s:
            k = random.randrange(len(s))
            assert wm.kth_smallest(l, r, k) == s[k]
            assert wm.kth_largest(l, r, k) == s[-1 - k]
        k = random.randrange(len(s) + 1)
        assert wm.sum_smallest(l, r, k) == sum(s[:k])
        assert wm.sum_largest(l, r, k) == sum(s[len(s) - k:])
# 空の配列
wm = m.WaveletMatrix([], with_sum=True)
assert wm.count_less(0, 0, 5) == 0 and wm.range_sum(0, 0, 0, 5) == 0 and wm.sum_smallest(0, 0, 0) == 0
print("ok")
