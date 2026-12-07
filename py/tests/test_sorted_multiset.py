import random
from bisect import bisect_left, bisect_right

from _load import load

m = load("ds/sorted_multiset")
random.seed(7)


def check(s, ref, multi, hi):
    # ref: ソート済みリスト（愚直）
    for _ in range(300):
        t = random.randrange(13)
        x = random.randint(-2, hi)
        if t <= 2:
            if multi or x not in ref:
                assert s.add(x) is True
                ref.insert(bisect_left(ref, x), x)
            else:
                assert s.add(x) is False
        elif t == 3:
            if x in ref:
                assert s.discard(x) is True
                ref.remove(x)
            else:
                assert s.discard(x) is False
        elif t == 4:
            assert (x in s) == (x in ref)
            assert s.count(x) == ref.count(x)
        elif t == 5:
            c = [v for v in ref if v < x]
            assert s.lt(x) == (c[-1] if c else None)
            c = [v for v in ref if v <= x]
            assert s.le(x) == (c[-1] if c else None)
        elif t == 6:
            c = [v for v in ref if v > x]
            assert s.gt(x) == (c[0] if c else None)
            c = [v for v in ref if v >= x]
            assert s.ge(x) == (c[0] if c else None)
        elif t == 7:
            assert s.index(x) == bisect_left(ref, x)
            assert s.index_right(x) == bisect_right(ref, x)
        elif t == 8 and ref:
            k = random.randrange(-len(ref), len(ref))
            assert s[k] == ref[k]
        elif t == 9 and ref:
            k = random.randrange(-len(ref), len(ref))
            assert s.pop(k) == ref.pop(k)
        elif t == 10 and ref:
            assert s.pop() == ref.pop()
        elif t == 11:
            assert list(s) == ref
            assert list(reversed(s)) == ref[::-1]
        assert len(s) == len(ref)
        # バケットが空でないこと・整列していること
        assert all(b for b in s.a)
    assert list(s) == ref


for _ in range(60):
    hi = random.choice([3, 10, 1000])
    init = [random.randint(-2, hi) for _ in range(random.choice([0, 1, 5, 100]))]
    check(m.SortedMultiset(init), sorted(init), True, hi)
    check(m.SortedSet(init), sorted(set(init)), False, hi)

# 大きめ: バケット分割が起きるサイズ
s = m.SortedMultiset()
ref = []
for _ in range(20000):
    x = random.randint(0, 10 ** 9)
    s.add(x)
    ref.append(x)
ref.sort()
assert list(s) == ref and len(s.a) > 1
for k in (0, 1, 777, 19999, -1, -5000):
    assert s[k] == ref[k]
random.shuffle(ref)
for x in ref[:15000]:
    assert s.discard(x)
assert list(s) == sorted(ref[15000:])

# 空のとき
s = m.SortedSet()
assert s.lt(1) is None and s.ge(1) is None and s.index(5) == 0 and 3 not in s and not s.discard(3)
print("ok")
