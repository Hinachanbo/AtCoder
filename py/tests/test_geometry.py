import random
from fractions import Fraction
from _load import load

g = load("misc/geometry")
random.seed(14)


def rp(k):
    return (random.randint(-k, k), random.randint(-k, k))


def on_seg_brute(a, b, p):
    # p = a + t(b - a), 0 <= t <= 1
    if a == b:
        return p == a
    dx, dy = b[0] - a[0], b[1] - a[1]
    if dx:
        t = Fraction(p[0] - a[0], dx)
    else:
        t = Fraction(p[1] - a[1], dy)
    return 0 <= t <= 1 and (a[0] + t * dx, a[1] + t * dy) == p


def seg_brute(a, b, c, d):
    # 有理数で厳密に解く
    r = (b[0] - a[0], b[1] - a[1])
    s = (d[0] - c[0], d[1] - c[1])
    den = r[0] * s[1] - r[1] * s[0]
    if den != 0:
        qp = (c[0] - a[0], c[1] - a[1])
        t = Fraction(qp[0] * s[1] - qp[1] * s[0], den)
        u = Fraction(qp[0] * r[1] - qp[1] * r[0], den)
        return 0 <= t <= 1 and 0 <= u <= 1
    return on_seg_brute(a, b, c) or on_seg_brute(a, b, d) or on_seg_brute(c, d, a) or on_seg_brute(c, d, b)


for _ in range(2500):
    k = random.choice([2, 3, 6])
    a, b, c, d = rp(k), rp(k), rp(k), rp(k)
    assert g.on_segment(a, b, c) == on_seg_brute(a, b, c)
    assert g.segments_intersect(a, b, c, d) == seg_brute(a, b, c, d), (a, b, c, d)
    assert g.lattice_points_on_segment(a, b) == sum(
        1 for x in range(-k, k + 1) for y in range(-k, k + 1) if on_seg_brute(a, b, (x, y)))

# 凸包
for _ in range(600):
    k = random.choice([1, 2, 4, 10])
    pts = [rp(k) for _ in range(random.randint(0, 12))]
    for col in (False, True):
        h = g.convex_hull(pts, col)
        n = len(h)
        us = sorted(set(pts))
        assert len(set(h)) == n and set(h) <= set(us)
        if len(us) <= 2:
            assert h == us
            continue
        all_col = all(g.cross(us[0], us[-1], p) == 0 for p in us)
        if all_col:
            assert h == (us if col else [us[0], us[-1]])
            continue
        assert h[0] == us[0]
        for i in range(n):
            v = g.cross(h[i], h[(i + 1) % n], h[(i + 2) % n])
            assert v >= 0 if col else v > 0
        assert g.polygon_area2(h) > 0
        # 全点が内側または境界、境界上の点の扱い
        for p in us:
            s = [g.cross(h[i], h[(i + 1) % n], p) for i in range(n)]
            assert min(s) >= 0
            exp = 1 if min(s) == 0 else 2
            assert g.point_in_polygon(h, p) == exp
            if exp == 1 and col:
                assert p in h
        # 外部の点
        for _ in range(5):
            p = rp(k + 2)
            s = [g.cross(h[i], h[(i + 1) % n], p) for i in range(n)]
            exp = 0 if min(s) < 0 else (1 if min(s) == 0 else 2)
            assert g.point_in_polygon(h, p) == exp
            assert g.point_in_polygon(h[::-1], p) == exp
    h = g.convex_hull(pts)
    exp = max((g.dist2(p, q) for p in pts for q in pts), default=0)
    assert g.convex_diameter2(h) == exp, (pts, h)

# 非凸: ヒストグラム型の多角形（座標を 4 倍して、斜め隣で内部判定する）
for _ in range(300):
    kk = random.randint(1, 5)
    hs = [random.randint(1, 4) for _ in range(kk)]
    poly = [(0, 0), (4 * kk, 0)]
    for i in range(kk - 1, -1, -1):
        poly.append((4 * (i + 1), 4 * hs[i]))
        poly.append((4 * i, 4 * hs[i]))
    # 連続する重複点を除く
    q = []
    for p in poly:
        if not q or q[-1] != p:
            q.append(p)
    if q[0] == q[-1]:
        q.pop()
    poly = q

    def closed(x, y):
        return any(4 * i <= x <= 4 * (i + 1) and 0 <= y <= 4 * hs[i] for i in range(kk))

    assert g.polygon_area2(poly) == 2 * 16 * sum(hs)
    for _ in range(40):
        x = random.randint(-2, 4 * kk + 2)
        y = random.randint(-2, 18)
        if not closed(x, y):
            exp = 0
        elif all(closed(x + dx, y + dy) for dx in (-1, 1) for dy in (-1, 1)):
            exp = 2
        else:
            exp = 1
        assert g.point_in_polygon(poly, (x, y)) == exp, (poly, x, y, exp)
        assert g.point_in_polygon(poly[::-1], (x, y)) == exp

# 偏角ソート
for _ in range(500):
    k = random.choice([1, 3, 8])
    o = rp(2)
    pts = [rp(k) for _ in range(random.randint(0, 12))]
    res = g.angle_sort(pts, o)
    assert sorted(res) == sorted(pts)

    def key(p):
        x, y = p[0] - o[0], p[1] - o[1]
        if x == 0 and y == 0:
            return (-1, 0, 0)
        # 厳密な偏角比較: 半平面 + 傾き
        if y > 0 or (y == 0 and x > 0):
            hf = 0
        else:
            hf = 1
            x, y = -x, -y
        # [0, π) で cot が単調減少
        return (hf, 0 if y == 0 else 1, -Fraction(x, y) if y else 0)

    assert [key(p) for p in res] == sorted(key(p) for p in pts)
    # 安定性
    exp = sorted(range(len(pts)), key=lambda i: key(pts[i]))
    assert res == [pts[i] for i in exp]
assert g.ccw((0, 0), (1, 0), (1, 1)) == 1 and g.ccw((0, 0), (1, 0), (1, -1)) == -1 and g.ccw((0, 0), (1, 0), (2, 0)) == 0
print("ok")
