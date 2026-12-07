import random
from _load import load

m = load("ds/treap")
random.seed(7)

# 非可換な演算（文字列の連結に相当: タプルの連結）で検証
op = lambda a, b: a + b
for _ in range(300):
    n = random.randint(0, 12)
    a = [(random.randint(0, 9),) for _ in range(n)]
    t = m.ImplicitTreap(op, (), a)
    for _ in range(80):
        q = random.randint(0, 7)
        n = len(a)
        assert len(t) == n
        if q == 0:
            k = random.randint(0, n)
            x = (random.randint(0, 9),)
            a.insert(k, x)
            t.insert(k, x)
        elif q == 1 and n:
            k = random.randrange(n)
            assert t.erase(k) == a.pop(k)
        elif q == 2 and n:
            k = random.randrange(n)
            assert t.get(k) == a[k] and t[k] == a[k]
        elif q == 3 and n:
            k = random.randrange(n)
            x = (random.randint(0, 9),)
            a[k] = x
            t.set(k, x)
        elif q == 4:
            l, r = sorted((random.randint(0, n), random.randint(0, n)))
            exp = ()
            for x in a[l:r]:
                exp += x
            assert t.prod(l, r) == exp
        elif q == 5:
            l, r = sorted((random.randint(0, n), random.randint(0, n)))
            a[l:r] = a[l:r][::-1]
            t.reverse(l, r)
        elif q == 6:
            l, mid, r = sorted((random.randint(0, n), random.randint(0, n), random.randint(0, n)))
            if l < mid < r:
                a[l:r] = a[mid:r] + a[l:mid]
            t.rotate(l, mid, r)
        else:
            x = (random.randint(0, 9),)
            a.append(x)
            t.append(x)
        if random.random() < 0.2:
            assert t.to_list() == a
            exp = ()
            for x in a:
                exp += x
            assert t.all_prod() == exp
    assert t.to_list() == a

# op なし
a = list(range(50))
t = m.ImplicitTreap(data=a)
for _ in range(500):
    l, r = sorted((random.randint(0, len(a)), random.randint(0, len(a))))
    a[l:r] = a[l:r][::-1]
    t.reverse(l, r)
    if random.random() < 0.3 and a:
        k = random.randrange(len(a))
        assert t.erase(k) == a.pop(k)
    if random.random() < 0.3:
        k = random.randint(0, len(a))
        a.insert(k, 100)
        t.insert(k, 100)
assert t.to_list() == a

# 大きめ: 昇順挿入でも深くなりすぎない（非再帰なので落ちない）
n = 50000
t = m.ImplicitTreap(lambda x, y: x + y, 0, range(n))
assert t.prod(0, n) == n * (n - 1) // 2
t.reverse(0, n)
assert t.get(0) == n - 1 and t.prod(0, 10) == sum(range(n - 10, n))
print("ok")
