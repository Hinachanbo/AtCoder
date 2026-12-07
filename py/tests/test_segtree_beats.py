import random
from _load import load

m = load("ds/segtree_beats")
random.seed(3)

for case in range(400):
    n = random.randrange(1, 25) if case % 8 else random.choice([32, 33, 64, 70])
    w = random.choice([3, 20, 10**9, 10**15])
    a = [random.randrange(-w, w + 1) for _ in range(n)]
    seg = m.SegTreeBeats(a)
    for _ in range(80):
        t = random.randrange(7)
        l = random.randrange(n + 1)
        r = random.randrange(n + 1)
        if l > r:
            l, r = r, l
        x = random.randrange(-w, w + 1)
        if t == 0:
            seg.chmin(l, r, x)
            for i in range(l, r):
                a[i] = min(a[i], x)
        elif t == 1:
            seg.chmax(l, r, x)
            for i in range(l, r):
                a[i] = max(a[i], x)
        elif t == 2:
            seg.add(l, r, x)
            for i in range(l, r):
                a[i] += x
        elif t == 3:
            seg.update(l, r, x)
            for i in range(l, r):
                a[i] = x
        elif t == 4:
            assert seg.sum(l, r) == sum(a[l:r])
        elif t == 5:
            assert seg.max(l, r) == (max(a[l:r]) if l < r else -seg.INF)
        else:
            assert seg.min(l, r) == (min(a[l:r]) if l < r else seg.INF)
    assert [seg.sum(i, i + 1) for i in range(n)] == a
print("ok")
