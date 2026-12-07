import random
from math import gcd

from _load import load

m = load("ds/sparse_table")
random.seed(6)

for n in list(range(1, 40)) + [63, 64, 65, 100]:
    for _ in range(5):
        a = [random.randint(-50, 50) for _ in range(n)]
        st_min = m.SparseTable(a)
        st_max = m.SparseTable(a, max)
        b = [abs(x) for x in a]
        st_gcd = m.SparseTable(b, gcd)
        dst_sum = m.DisjointSparseTable(a, lambda x, y: x + y)
        # 非可換: 文字列連結
        s = [chr(97 + random.randrange(26)) for _ in range(n)]
        dst_str = m.DisjointSparseTable(s, lambda x, y: x + y)
        for l in range(n):
            for r in range(l + 1, n + 1):
                assert st_min.prod(l, r) == min(a[l:r])
                assert st_max.prod(l, r) == max(a[l:r])
                g = 0
                for x in b[l:r]:
                    g = gcd(g, x)
                assert st_gcd.prod(l, r) == g
                assert dst_sum.prod(l, r) == sum(a[l:r])
                assert dst_str.prod(l, r) == "".join(s[l:r])
print("ok")
