import random
from _load import load

m = load("string/manacher")
random.seed(3)

for _ in range(3000):
    n = random.randint(0, 25)
    k = random.randint(1, 3)
    s = "".join(random.choice("abc"[:k]) for _ in range(n))
    r = m.manacher_odd(s)
    for i in range(n):
        x = 0
        while i - x >= 0 and i + x < n and s[i - x] == s[i + x]:
            x += 1
        assert r[i] == x
    p = m.manacher(s)
    assert len(p) == max(0, 2 * n - 1)
    for c in range(2 * n - 1):
        # 中心 c/2
        if c % 2 == 0:
            l = r_ = c // 2
        else:
            l = c // 2 + 1
            r_ = c // 2
            # 空から始める
        best = 0
        if c % 2 == 0:
            while l >= 0 and r_ < n and s[l] == s[r_]:
                best = r_ - l + 1
                l -= 1
                r_ += 1
        else:
            l = c // 2
            r_ = c // 2 + 1
            while l >= 0 and r_ < n and s[l] == s[r_]:
                best = r_ - l + 1
                l -= 1
                r_ += 1
        assert p[c] == best, (s, c, p)
    pal = m.Palindrome(s)
    for l in range(n + 1):
        for r_ in range(l, n + 1):
            assert pal.is_palindrome(l, r_) == (s[l:r_] == s[l:r_][::-1])
assert m.manacher([1, 2, 1]) == [1, 0, 3, 0, 1]
print("ok")
