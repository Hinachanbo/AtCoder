import random

from _load import load

m = load("ds/partially_persistent_union_find")
random.seed(13)

for _ in range(300):
    n = random.randint(1, 10)
    uf = m.PartiallyPersistentUnionFind(n)
    # snaps[t] = 時刻 t の成分ラベル
    comp = list(range(n))
    snaps = [comp]
    for _ in range(40):
        a = random.randrange(n)
        b = random.randrange(n)
        if random.random() < 0.4:
            ca, cb = comp[a], comp[b]
            assert uf.merge(a, b) == (ca != cb)
            if ca != cb:
                comp = [ca if c == cb else c for c in comp]
            snaps.append(comp)
            assert uf.now == len(snaps) - 1
        else:
            t = random.randint(0, uf.now)
            c = snaps[t]
            assert uf.same(a, b, t) == (c[a] == c[b])
            assert uf.size(a, t) == c.count(c[a])
            assert c[uf.leader(a, t)] == c[a]
            assert uf.same(a, b) == (comp[a] == comp[b])
            assert uf.size(a) == comp.count(comp[a])
            exp = None
            for tt in range(len(snaps)):
                if snaps[tt][a] == snaps[tt][b]:
                    exp = tt
                    break
            assert uf.first_same(a, b) == exp
print("ok")
