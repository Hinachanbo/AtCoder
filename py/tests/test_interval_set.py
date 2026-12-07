import random
from _load import load

m = load("ds/interval_set")
random.seed(11)

for case in range(500):
    W = random.choice([6, 15, 40])
    s = m.IntervalSet()
    have = [False] * (W + 2)
    for _ in range(60):
        t = random.randrange(6)
        l = random.randrange(W + 1)
        r = random.randrange(W + 1)
        if random.random() < 0.8 and l > r:
            l, r = r, l
        if t == 0:
            exp = sum(1 for i in range(l, r) if not have[i])
            assert s.add(l, r) == exp
            for i in range(l, r):
                have[i] = True
        elif t == 1:
            exp = sum(1 for i in range(l, r) if have[i])
            assert s.remove(l, r) == exp
            for i in range(l, r):
                have[i] = False
        elif t == 2:
            x = random.randrange(W)
            if random.random() < 0.5:
                assert s.add_point(x) == (0 if have[x] else 1)
                have[x] = True
            else:
                assert s.remove_point(x) == (1 if have[x] else 0)
                have[x] = False
        # 愚直に区間列を作る
        iv = []
        i = 0
        while i <= W:
            if have[i]:
                j = i
                while have[j]:
                    j += 1
                iv.append((i, j))
                i = j
            else:
                i += 1
        assert list(s) == iv, (list(s), iv)
        assert len(s) == len(iv)
        assert s.total == sum(have)
        for x in range(-1, W + 2):
            inside = 0 <= x <= W and have[x]
            assert (x in s) == inside
            g = None
            for a, b in iv:
                if a <= x < b:
                    g = (a, b)
            assert s.get(x) == g
            assert s.mex(x) == (g[1] if g else x)
        x = random.randrange(W + 1)
        y = random.randrange(W + 1)
        assert s.same(x, y) == any(a <= x < b and a <= y < b for a, b in iv)
assert m.IntervalSet().mex() == 0
print("ok")
