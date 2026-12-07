import random
from _load import load

m = load("ds/persistent_segtree")
random.seed(2)

for case in range(300):
    n = random.randrange(1, 20)
    if random.random() < 0.5:
        op, e = (lambda a, b: a + b), 0
        gen = lambda: random.randrange(-5, 10)
    else:
        op, e = (lambda a, b: a + b), ""
        gen = lambda: random.choice("abc")
    a = [gen() for _ in range(n)]
    seg = m.PersistentSegTree(op, e, a)
    vers = [(seg.root, a[:])]
    for _ in range(40):
        t = random.randrange(3)
        root, arr = random.choice(vers)
        if t == 0:
            p = random.randrange(n)
            x = gen()
            nr = seg.set(root, p, x)
            b = arr[:]
            b[p] = x
            vers.append((nr, b))
        elif t == 1:
            p = random.randrange(n)
            assert seg.get(root, p) == arr[p]
        else:
            l = random.randrange(n + 1)
            r = random.randrange(l, n + 1)
            exp = e
            for v in arr[l:r]:
                exp = op(exp, v)
            assert seg.prod(root, l, r) == exp
            tot = e
            for v in arr:
                tot = op(tot, v)
            assert seg.all_prod(root) == tot
# 整数 n での初期化
seg = m.PersistentSegTree(max, -1, 5)
r1 = seg.set(seg.root, 3, 7)
assert seg.prod(seg.root, 0, 5) == -1 and seg.prod(r1, 0, 5) == 7 and seg.prod(r1, 0, 3) == -1
print("ok")
