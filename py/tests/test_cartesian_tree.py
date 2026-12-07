import random
from _load import load

m = load("ds/cartesian_tree")
random.seed(12)

assert m.cartesian_tree([]) == (-1, [], [], [])
for case in range(1000):
    n = random.randrange(1, 25)
    a = [random.randrange(random.choice([2, 5, 100])) for _ in range(n)]
    root, par, left, right = m.cartesian_tree(a)

    exp_par = [-1] * n
    exp_left = [-1] * n
    exp_right = [-1] * n
    exp_lo = [0] * n
    exp_hi = [0] * n

    def build(l, r, p):
        if l >= r:
            return -1
        i = min(range(l, r), key=lambda j: (a[j], j))
        exp_par[i] = p
        exp_lo[i] = l
        exp_hi[i] = r
        exp_left[i] = build(l, i, i)
        exp_right[i] = build(i + 1, r, i)
        return i

    exp_root = build(0, n, -1)
    assert root == exp_root
    assert par == exp_par and left == exp_left and right == exp_right
    lo, hi = m.subtree_ranges(a)
    assert lo == exp_lo and hi == exp_hi
print("ok")
