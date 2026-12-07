import random
from _load import load

m = load("string/z_algorithm")
random.seed(2)


def lcp(a, b):
    c = 0
    while c < len(a) and c < len(b) and a[c] == b[c]:
        c += 1
    return c


for _ in range(3000):
    n = random.randint(0, 25)
    k = random.randint(1, 3)
    s = "".join(random.choice("abc"[:k]) for _ in range(n))
    assert m.z_algorithm(s) == [lcp(s, s[i:]) for i in range(n)]
    assert m.z_algorithm(list(s)) == [lcp(s, s[i:]) for i in range(n)]
    b = m.mp_table(s)
    assert b[0] == -1 and len(b) == n + 1
    for i in range(1, n + 1):
        best = 0
        for l in range(i - 1, 0, -1):
            if s[:l] == s[i - l:i]:
                best = l
                break
        assert b[i] == best
    p = "".join(random.choice("abc"[:k]) for _ in range(random.randint(0, 5)))
    exp = [i for i in range(n - len(p) + 1) if s[i:i + len(p)] == p]
    assert m.kmp_search(s, p) == exp, (s, p)
    assert m.z_search(s, p) == exp
    per = 0
    if n:
        per = next(q for q in range(1, n + 1) if all(s[i] == s[i + q] for i in range(n - q)))
    assert m.min_period(s) == per
print("ok")
