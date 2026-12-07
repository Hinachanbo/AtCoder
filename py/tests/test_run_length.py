import random
from itertools import groupby
from _load import load

m = load("string/run_length")
random.seed(7)
for _ in range(2000):
    n = random.randint(0, 30)
    s = "".join(random.choice("ab") for _ in range(n))
    exp = [(c, len(list(g))) for c, g in groupby(s)]
    assert m.rle(s) == exp
    assert m.rle(list(s)) == exp
    assert "".join(m.rle_decode(exp)) == s
    rg = m.rle_ranges(s)
    assert [(c, r - l) for c, l, r in rg] == exp
    for c, l, r in rg:
        assert s[l:r] == c * (r - l)
print("ok")
