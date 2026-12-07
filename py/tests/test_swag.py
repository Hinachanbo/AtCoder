import random
from math import gcd
from _load import load

m = load("ds/swag")
random.seed(8)

for case in range(300):
    kind = random.randrange(3)
    if kind == 0:
        op, e, gen = gcd, 0, lambda: random.randrange(1, 60)
    elif kind == 1:
        op, e, gen = (lambda a, b: a + b), "", lambda: random.choice("abc")
    else:
        op, e, gen = min, 10**9, lambda: random.randrange(100)
    q = m.SWAG(op, e)
    a = []
    for _ in range(80):
        t = random.randrange(3)
        if t == 0 or not a:
            x = gen()
            q.push(x)
            a.append(x)
        elif t == 1:
            q.pop()
            a.pop(0)
        exp = e
        for v in a:
            exp = op(exp, v)
        assert q.prod() == exp
        assert len(q) == len(a)

for case in range(500):
    n = random.randrange(0, 20)
    a = [random.randrange(-5, 6) for _ in range(n)]
    k = random.randrange(0, n + 3)
    exp_min = [min(a[i:i + k]) for i in range(n - k + 1)] if 1 <= k <= n else []
    exp_max = [max(a[i:i + k]) for i in range(n - k + 1)] if 1 <= k <= n else []
    assert m.sliding_window_min(a, k) == exp_min
    assert m.sliding_window_min(a, k, is_min=False) == exp_max
print("ok")
