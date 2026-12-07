import random
from _load import load

m = load("string/lcp_query")
random.seed(9)
for it in range(700):
    n = random.randint(0, 30)
    k = random.choice([1, 2, 3, 26])
    s = "".join(random.choice("abcdefghijklmnopqrstuvwxyz"[:k]) for _ in range(n))
    q = m.LCPQuery(s if it % 2 else [ord(c) for c in s])
    assert q.sa == sorted(range(n), key=lambda i: s[i:])
    for i in range(n):
        assert q.rank[q.sa[i]] == i

    def lcp(a, b):
        h = 0
        while h < len(a) and h < len(b) and a[h] == b[h]:
            h += 1
        return h
    for i in range(n + 1):
        for j in range(n + 1):
            assert q.lcp(i, j) == lcp(s[i:], s[j:]), (s, i, j)
    for _ in range(150):
        l1 = random.randint(0, n)
        r1 = random.randint(l1, n)
        l2 = random.randint(0, n)
        r2 = random.randint(l2, n)
        a = s[l1:r1]
        b = s[l2:r2]
        assert q.lcp_sub(l1, r1, l2, r2) == lcp(a, b)
        assert q.compare(l1, r1, l2, r2) == (a > b) - (a < b), (s, l1, r1, l2, r2)
        assert q.equal(l1, r1, l2, r2) == (a == b)
        cnt = sum(1 for i in range(n - len(a) + 1) if s[i:i + len(a)] == a) if a else n
        assert q.count(l1, r1) == cnt, (s, l1, r1)
        lo, hi = q.range(l1, r1)
        if a:
            assert sorted(q.sa[lo:hi]) == [i for i in range(n) if s[i:i + len(a)] == a]
s = "ab" * 50000
q = m.LCPQuery(s)
assert q.lcp(0, 2) == 99998 and q.lcp(0, 1) == 0 and q.count(0, 2) == 50000
print("ok")
