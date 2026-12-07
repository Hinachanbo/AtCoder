import random
from _load import load

m = load("string/suffix_array")
random.seed(4)


def lcp(a, b):
    c = 0
    while c < len(a) and c < len(b) and a[c] == b[c]:
        c += 1
    return c


def check(s):
    n = len(s)
    sa = m.suffix_array(s)
    exp = sorted(range(n), key=lambda i: s[i:])
    assert sa == exp, (s, sa, exp)
    lc = m.lcp_array(s, sa)
    assert lc == [lcp(s[sa[i]:], s[sa[i + 1]:]) for i in range(n - 1)]
    return sa


for it in range(500):
    n = random.randint(0, 40)
    k = random.randint(1, 4)
    s = "".join(random.choice("abcd"[:k]) for _ in range(n))
    sa = check(s)
    subs = set(s[i:j] for i in range(n) for j in range(i + 1, n + 1))
    assert m.count_distinct_substrings(s) == len(subs)
    for _ in range(5):
        p = "".join(random.choice("abcd"[:k]) for _ in range(random.randint(1, 4)))
        lo, hi = m.sa_search(s, sa, p)
        assert sorted(sa[lo:hi]) == [i for i in range(n - len(p) + 1) if s[i:i + len(p)] == p]
# 整数列（負数・大きい値）
for it in range(500):
    n = random.randint(0, 30)
    a = [random.choice([-10 ** 9, -1, 0, 5, 10 ** 18]) for _ in range(n)]
    check(a)
# 再帰が複数段になる長めのケース
for it in range(3):
    n = random.randint(500, 2000)
    k = random.randint(1, 3)
    s = "".join(random.choice("abc"[:k]) for _ in range(n))
    check(s)
check("ab" * 500)
check("a" * 1000)
check("abracadabra" * 50)
print("ok")
