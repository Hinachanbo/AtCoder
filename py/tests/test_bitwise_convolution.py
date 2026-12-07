import random
from _load import load

m = load("math/bitwise_convolution")
random.seed(7)

for _ in range(400):
    n = random.randrange(0, 7)
    size = 1 << n
    mod = random.choice([None, 998244353, 7, 10**9 + 7])
    hi = 20 if mod is None else mod
    a = [random.randrange(-hi, hi) for _ in range(size)]
    b = [random.randrange(-hi, hi) for _ in range(size)]
    if random.random() < 0.2:
        a = [x if random.random() < 0.3 else 0 for x in a]
    red = (lambda x: x) if mod is None else (lambda x: x % mod)
    ex = [0] * size
    ea = [0] * size
    eo = [0] * size
    es = [0] * size
    for i in range(size):
        for j in range(size):
            v = a[i] * b[j]
            ex[i ^ j] += v
            ea[i & j] += v
            eo[i | j] += v
            if i & j == 0:
                es[i | j] += v
    a0, b0 = a[:], b[:]
    assert m.xor_convolution(a, b, mod) == [red(x) for x in ex]
    assert m.and_convolution(a, b, mod) == [red(x) for x in ea]
    assert m.or_convolution(a, b, mod) == [red(x) for x in eo]
    assert m.subset_convolution(a, b, mod) == [red(x) for x in es]
    assert a == a0 and b == b0

    w = m.walsh_hadamard(m.walsh_hadamard(a[:], mod), mod)
    assert w == [red(x * size) for x in a]
    w = m.walsh_hadamard(a[:], mod)
    assert w == [red(sum(a[t] * (-1) ** bin(s & t).count("1") for t in range(size))) for s in range(size)]
print("ok")
