import random

from _load import load

m = load("ds/union_find")
random.seed(1)

for _ in range(300):
    n = random.randint(1, 12)
    uf = m.UnionFind(n)
    comp = list(range(n))  # 愚直: 成分ラベル
    for _ in range(random.randint(0, 30)):
        a = random.randrange(n)
        b = random.randrange(n)
        t = random.randrange(4)
        if t == 0:
            exp = comp[a] != comp[b]
            assert uf.merge(a, b) == exp
            if exp:
                ca, cb = comp[a], comp[b]
                comp = [ca if c == cb else c for c in comp]
        elif t == 1:
            assert uf.same(a, b) == (comp[a] == comp[b])
        elif t == 2:
            assert uf.size(a) == comp.count(comp[a])
            assert comp[uf.leader(a)] == comp[a]
        else:
            assert uf.count == len(set(comp))
            g = sorted(sorted(x) for x in uf.groups())
            d = {}
            for i, c in enumerate(comp):
                d.setdefault(c, []).append(i)
            assert g == sorted(d.values())

# 大きめ（再帰しないことの確認）
n = 200000
uf = m.UnionFind(n)
for i in range(n - 1):
    uf.merge(i + 1, i)
assert uf.size(0) == n and uf.count == 1
print("ok")
