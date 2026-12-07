import random
from _load import load

m = load("ds/sqrt_decomposition")
random.seed(10)

for case in range(400):
    n = random.randrange(1, 40)
    kind = random.randrange(3)
    b = random.choice([None, 1, 2, 5, 100])
    if kind == 0:
        op, e, inv, gen = (lambda x, y: x + y), 0, (lambda x: -x), lambda: random.randrange(-9, 10)
    elif kind == 1:
        op, e, inv, gen = min, 10**9, None, lambda: random.randrange(100)
    else:
        op, e, inv, gen = (lambda x, y: x + y), "", None, lambda: random.choice("abc")
    a = [gen() for _ in range(n)]
    sd = m.SqrtDecomposition(op, e, a, inv=inv, b=b)
    for _ in range(60):
        t = random.randrange(4)
        if t == 0:
            k = random.randrange(n)
            x = gen()
            sd.set(k, x)
            a[k] = x
        elif t == 1 and kind != 2:
            k = random.randrange(n)
            x = gen()
            sd.add(k, x)
            a[k] = op(a[k], x)
        elif t == 2:
            k = random.randrange(n)
            assert sd.get(k) == a[k]
        else:
            l = random.randrange(n + 1)
            r = random.randrange(n + 1)
            if l > r:
                l, r = r, l
            exp = e
            for v in a[l:r]:
                exp = op(exp, v)
            assert sd.prod(l, r) == exp
sd = m.SqrtDecomposition(max, -1, 7)
sd.set(6, 3)
assert sd.prod(0, 7) == 3 and sd.prod(0, 6) == -1
print("ok")
