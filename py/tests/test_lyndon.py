import random
from _load import load

m = load("string/lyndon")
random.seed(7)


def is_lyndon(w):
    return all(w < w[i:] for i in range(1, len(w)))


for it in range(6000):
    n = random.randint(0, 14)
    k = random.choice([1, 2, 3, 5])
    s = "".join(random.choice("abcde"[:k]) for _ in range(n))
    arg = s if it % 2 else [ord(c) for c in s]
    res = m.lyndon_factorization(arg)
    assert res[0] == 0 and res[-1] == n and all(res[i] < res[i + 1] for i in range(len(res) - 1))
    words = [s[res[i]:res[i + 1]] for i in range(len(res) - 1)]
    assert all(is_lyndon(w) for w in words)
    assert all(words[i] >= words[i + 1] for i in range(len(words) - 1))
    if n:
        assert res[-2] == min(range(n), key=lambda i: s[i:])
        rots = [s[i:] + s[:i] for i in range(n)]
        assert m.min_rotation(arg) == rots.index(min(rots))
        assert m.max_rotation(arg) == rots.index(max(rots))
        assert m.canonical_rotation(s) == min(rots)
assert m.lyndon_factorization("abcab") == [0, 3, 5]
assert m.lyndon_factorization("") == [0] and m.min_rotation("") == 0
s = "ab" * 100000
assert m.min_rotation(s) == 0 and len(m.lyndon_factorization(s)) == 100001
assert m.min_rotation("b" + "a" * 100000) == 1
print("ok")
