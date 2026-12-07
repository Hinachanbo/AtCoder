import random
from _load import load

m = load("math/xor_basis")
random.seed(7)

for it in range(800):
    bits = random.randint(1, 7)
    n = random.randint(0, 8)
    a = [random.randint(0, (1 << bits) - 1) for _ in range(n)]
    xb = m.XorBasis()
    span = {0}
    for x in a:
        new = x not in span
        assert xb.contains(x) == (not new)
        assert xb.add(x) == new
        if new:
            span |= {s ^ x for s in span}
        assert 1 << xb.rank == len(span)
    tops = [b.bit_length() for b in xb.basis]
    assert len(set(tops)) == len(tops) and 0 not in tops
    ss = sorted(span)
    for x in range(1 << bits):
        assert xb.contains(x) == (x in span)
        assert xb.max_xor(x) == max(x ^ s for s in span)
        assert xb.min_xor(x) == min(x ^ s for s in span)
    assert xb.max_xor() == ss[-1] and xb.min_xor() == 0
    assert [xb.kth(k) for k in range(len(ss))] == ss
    # kth のキャッシュが add 後に無効化されること
    y = random.randint(0, (1 << bits) - 1)
    if xb.add(y):
        span |= {s ^ y for s in span}
        ss = sorted(span)
    assert [xb.kth(k) for k in range(len(ss))] == ss
    # merge / コンストラクタ
    b2 = [random.randint(0, (1 << bits) - 1) for _ in range(random.randint(0, 4))]
    other = m.XorBasis(b2)
    xb.merge(other)
    for x in b2:
        span |= {s ^ x for s in span}
    assert 1 << xb.rank == len(span)
    assert all(xb.contains(x) == (x in span) for x in range(1 << bits))

xb = m.XorBasis(random.getrandbits(60) for _ in range(200))
assert xb.rank == 60 and xb.max_xor() == (1 << 60) - 1 and xb.kth(12345) == 12345
print("ok")
