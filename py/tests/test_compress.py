import random
from _load import load

m = load("misc/compress")
random.seed(13)
for _ in range(1000):
    a = [random.randint(-10, 10) for _ in range(random.randint(0, 20))]
    b = [random.randint(-10, 10) for _ in range(random.randint(0, 20))]
    comp, vals = m.compress(a)
    assert vals == sorted(set(a)) and [vals[i] for i in comp] == a
    (ca, cb), vals = m.compress_many(a, b)
    assert vals == sorted(set(a + b))
    assert [vals[i] for i in ca] == a and [vals[i] for i in cb] == b
    c = m.Compress(a)
    assert len(c) == len(set(a))
    for x in range(-12, 13):
        assert c.lower(x) == sum(1 for v in set(a) if v < x)
        assert c.upper(x) == sum(1 for v in set(a) if v <= x)
        if x in a:
            assert c[c.index(x)] == x
print("ok")
