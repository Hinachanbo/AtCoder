import random
from _load import load

m = load("string/rolling_hash")
RollingHash = m.RollingHash
random.seed(1)

for _ in range(300):
    n = random.randint(0, 30)
    k = random.randint(1, 3)
    s = "".join(random.choice("abc"[:k]) for _ in range(n))
    t = "".join(random.choice("abc"[:k]) for _ in range(random.randint(0, 30)))
    rs = RollingHash(s)
    rt = RollingHash(t)
    assert rs.all() == RollingHash.hash_of(s)
    for _ in range(50):
        l1 = random.randint(0, n); r1 = random.randint(l1, n)
        l2 = random.randint(0, n); r2 = random.randint(l2, n)
        assert (rs.get(l1, r1) == rs.get(l2, r2)) == (s[l1:r1] == s[l2:r2])
        l3 = random.randint(0, len(t)); r3 = random.randint(l3, len(t))
        assert (rs.get(l1, r1) == rt.get(l3, r3)) == (s[l1:r1] == t[l3:r3])
        # concat
        assert RollingHash.concat(rs.get(l1, r1), rt.get(l3, r3), r3 - l3) == RollingHash.hash_of(s[l1:r1] + t[l3:r3])
        # lcp
        def lcp(a, b):
            c = 0
            while c < len(a) and c < len(b) and a[c] == b[c]:
                c += 1
            return c
        assert rs.lcp(l1, l2) == lcp(s[l1:], s[l2:])
        assert rs.lcp(l1, l3, rt) == lcp(s[l1:], t[l3:])
# 整数リスト（0 を含む）
a = [0, 0, 1, 0]
ra = RollingHash(a)
assert ra.get(0, 1) != ra.get(0, 2)
assert ra.get(0, 2) != ra.get(1, 3)
assert ra.get(0, 1) == ra.get(3, 4)
# 長い連結（テーブル外）
assert RollingHash.concat(5, 0, 0) == 5
h = RollingHash.hash_of("a" * 1000)
assert RollingHash.concat(RollingHash.hash_of("a" * 400), RollingHash.hash_of("a" * 600), 600) == h
print("ok")
