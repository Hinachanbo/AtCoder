import random
from _load import load

m = load("dp/lcs")
random.seed(11)


def is_subseq(x, s):
    it = iter(s)
    return all(c in it for c in x)


for _ in range(2000):
    k = random.randint(1, 3)
    s = "".join(random.choice("abc"[:k]) for _ in range(random.randint(0, 9)))
    t = "".join(random.choice("abc"[:k]) for _ in range(random.randint(0, 9)))
    best = 0
    for mask in range(1 << len(s)):
        x = [s[i] for i in range(len(s)) if mask >> i & 1]
        if len(x) > best and is_subseq(x, t):
            best = len(x)
    assert m.lcs_length(s, t) == best
    r = m.lcs(s, t)
    assert isinstance(r, str) and len(r) == best and is_subseq(r, s) and is_subseq(r, t)
    pr = m.lcs_pairs(list(s), list(t))
    assert len(pr) == best
    assert all(s[i] == t[j] for i, j in pr)
    assert all(pr[i][0] < pr[i + 1][0] and pr[i][1] < pr[i + 1][1] for i in range(len(pr) - 1))
    assert m.lcs(list(s), list(t)) == list(r)
print("ok")
