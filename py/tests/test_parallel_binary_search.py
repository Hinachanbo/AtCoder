import random

from _load import load

m = load("misc/parallel_binary_search")
random.seed(1)

for _ in range(400):
    n = random.randint(1, 8)
    ne = random.randint(0, 12)
    edges = [(random.randrange(n), random.randrange(n)) for _ in range(ne)]
    q = random.randint(0, 10)
    qs = [(random.randrange(n), random.randrange(n)) for _ in range(q)]
    comp = []

    def init():
        comp[:] = list(range(n))

    def apply(t):
        a, b = edges[t]
        ca, cb = comp[a], comp[b]
        if ca != cb:
            for i in range(n):
                if comp[i] == cb:
                    comp[i] = ca

    def check(i):
        return comp[qs[i][0]] == comp[qs[i][1]]

    ans = m.parallel_binary_search(q, ne, init, apply, check)
    # 愚直
    exp = []
    for i in range(q):
        init()
        res = ne + 1
        for t in range(ne + 1):
            if check(i):
                res = t
                break
            if t < ne:
                apply(t)
        exp.append(res)
    assert ans == exp, (ans, exp)

# しきい値型: 累積和が x 以上になる最小個数
for _ in range(300):
    ne = random.randint(0, 20)
    a = [random.randint(0, 5) for _ in range(ne)]
    q = random.randint(1, 10)
    xs = [random.randint(0, 60) for _ in range(q)]
    s = [0]

    def init():
        s[0] = 0

    def apply(t):
        s[0] += a[t]

    ans = m.parallel_binary_search(q, ne, init, apply, lambda i: s[0] >= xs[i])
    for i in range(q):
        res = ne + 1
        for t in range(ne + 1):
            if sum(a[:t]) >= xs[i]:
                res = t
                break
        assert ans[i] == res
print("ok")
