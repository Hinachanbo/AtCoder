import random
from _load import load

m = load("ds/binary_trie")
random.seed(4)

for case in range(300):
    B = random.choice([1, 3, 5, 30])
    lim = 1 << min(B, random.choice([3, 5, 30]))
    bt = m.BinaryTrie(B)
    a = []
    for _ in range(80):
        t = random.randrange(7)
        x = random.randrange(lim)
        y = random.randrange(lim)
        if t <= 1:
            c = random.randrange(1, 3)
            bt.add(x, c)
            a += [x] * c
        elif t == 2:
            if a and random.random() < 0.7:
                x = random.choice(a)
            c = random.randrange(1, 3)
            k = min(c, a.count(x))
            assert bt.discard(x, c) == (k > 0)
            for _ in range(k):
                a.remove(x)
        elif t == 3:
            assert bt.count(x) == a.count(x)
            assert len(bt) == len(a)
        elif t == 4 and a:
            s = sorted(v ^ y for v in a)
            k = random.randrange(len(a))
            assert bt.kth(k, y) == s[k]
            assert bt.min_xor(y) == s[0]
            assert bt.max_xor(y) == s[-1]
        elif t == 5:
            x = random.randrange(-1, lim + 2)
            assert bt.count_less(x, y) == sum(1 for v in a if v ^ y < x)
            assert bt.count_less(1 << B) == len(a)
print("ok")
