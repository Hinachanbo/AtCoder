import random

from _load import load

m = load("ds/removable_heap")
random.seed(8)

for _ in range(400):
    init = [random.randint(-5, 5) for _ in range(random.randint(0, 5))]
    ref = list(init)
    h = m.RemovableHeap(init)
    d = m.DoubleEndedHeap(init)
    for _ in range(60):
        t = random.randrange(7)
        x = random.randint(-5, 5)
        if t <= 1:
            ref.append(x)
            h.push(x)
            d.push(x)
        elif t == 2:
            if x in ref:
                ref.remove(x)
                h.remove(x)
                assert d.remove(x) is True
            else:
                assert d.remove(x) is False
        elif t == 3:
            exp = min(ref) if ref else None
            assert h.top() == exp
            assert d.min() == exp
            assert d.max() == (max(ref) if ref else None)
        elif t == 4 and ref:
            exp = min(ref)
            ref.remove(exp)
            assert h.pop() == exp
            assert d.pop_min() == exp
        elif t == 5 and ref:
            exp = max(ref)
            ref.remove(exp)
            assert d.pop_max() == exp
            h.remove(exp)
        else:
            assert d.count(x) == ref.count(x)
            assert (x in d) == (x in ref)
        assert len(h) == len(ref) == len(d)
print("ok")
