from functools import cmp_to_key

"""
    整数幾何（点は (x, y) のタプル。すべて整数演算なので誤差なし）

    cross(o, a, b)            : ベクトル o→a と o→b の外積。正なら a→b が反時計回り
    dot(o, a, b)              : 内積
    dist2(a, b)               : 距離の2乗
    ccw(a, b, c)              : a→b→c の曲がり方。+1: 反時計回り / -1: 時計回り / 0: 一直線
    on_segment(a, b, p)       : 点 p が線分 ab 上（端点を含む）にあるか
    segments_intersect(a, b, c, d) : 線分 ab と線分 cd が共有点を持つか（端点で接する場合も True）
    convex_hull(points, collinear=False)
                              : 凸包を反時計回りで返す（始点は x 最小のうち y 最小の点）  O(N log N)
                                collinear=True なら辺上の点も含める。重複点は除かれる
    polygon_area2(poly)       : 多角形の符号付き面積の2倍（反時計回りなら正）
    point_in_polygon(poly, p) : 2: 内部 / 1: 境界上 / 0: 外部   O(N)（単純多角形なら凸でなくてよい）
    angle_sort(points, origin=(0, 0))
                              : origin から見た偏角 [0, 2π) の昇順にソートしたリスト（x 軸正方向から反時計回り）
                                origin と同じ点は先頭に置く。同じ偏角の点の順序は元の順序を保つ
    convex_diameter2(hull)    : 凸多角形（convex_hull の結果）の最遠点対の距離の2乗  O(N)
    lattice_points_on_segment(a, b) : 線分 ab 上の格子点の個数（端点を含む）

    使用例:
"""


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def dot(o, a, b):
    return (a[0] - o[0]) * (b[0] - o[0]) + (a[1] - o[1]) * (b[1] - o[1])


def dist2(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy


def ccw(a, b, c):
    v = cross(a, b, c)
    return (v > 0) - (v < 0)


def on_segment(a, b, p):
    return cross(a, b, p) == 0 and dot(p, a, b) <= 0


def segments_intersect(a, b, c, d):
    d1 = ccw(a, b, c)
    d2 = ccw(a, b, d)
    d3 = ccw(c, d, a)
    d4 = ccw(c, d, b)
    if d1 * d2 < 0 and d3 * d4 < 0:
        return True
    if d1 == 0 and dot(c, a, b) <= 0:
        return True
    if d2 == 0 and dot(d, a, b) <= 0:
        return True
    if d3 == 0 and dot(a, c, d) <= 0:
        return True
    if d4 == 0 and dot(b, c, d) <= 0:
        return True
    return False


def convex_hull(points, collinear=False):
    pts = sorted(set(points))
    n = len(pts)
    if n <= 2:
        return pts
    lower = []
    for p in pts:
        if collinear:
            while len(lower) >= 2 and cross(lower[-2], lower[-1], p) < 0:
                lower.pop()
        else:
            while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
                lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        if collinear:
            while len(upper) >= 2 and cross(upper[-2], upper[-1], p) < 0:
                upper.pop()
        else:
            while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
                upper.pop()
        upper.append(p)
    if collinear and len(lower) == n and len(upper) == n:
        # 全点が一直線上
        return pts
    return lower[:-1] + upper[:-1]


def polygon_area2(poly):
    s = 0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i - 1]
        x2, y2 = poly[i]
        s += x1 * y2 - x2 * y1
    return s


def point_in_polygon(poly, p):
    px, py = p
    inside = False
    n = len(poly)
    for i in range(n):
        a = poly[i - 1]
        b = poly[i]
        if on_segment(a, b, p):
            return 1
        if (a[1] > py) != (b[1] > py):
            # 辺が p を通る水平線をまたぐ。交点が p より右にあるなら反転
            if a[1] > b[1]:
                a, b = b, a
            if cross(a, b, p) > 0:
                inside = not inside
    return 2 if inside else 0


def angle_sort(points, origin=(0, 0)):
    ox, oy = origin

    def half(p):
        x = p[0] - ox
        y = p[1] - oy
        if x == 0 and y == 0:
            return -1
        return 0 if (y > 0 or (y == 0 and x > 0)) else 1

    def cmp(p, q):
        hp = half(p)
        hq = half(q)
        if hp != hq:
            return -1 if hp < hq else 1
        if hp == -1:
            return 0
        v = (p[0] - ox) * (q[1] - oy) - (p[1] - oy) * (q[0] - ox)
        return -1 if v > 0 else (1 if v < 0 else 0)

    return sorted(points, key=cmp_to_key(cmp))


def convex_diameter2(hull):
    n = len(hull)
    if n <= 1:
        return 0
    if n == 2:
        return dist2(hull[0], hull[1])
    best = 0
    j = 1
    for i in range(n):
        a = hull[i]
        b = hull[(i + 1) % n]
        # 辺 ab から最も遠い点まで j を進める
        while True:
            nj = (j + 1) % n
            if cross(a, b, hull[nj]) > cross(a, b, hull[j]):
                j = nj
            else:
                break
        d = dist2(a, hull[j])
        if d > best:
            best = d
        d = dist2(b, hull[j])
        if d > best:
            best = d
    return best


def lattice_points_on_segment(a, b):
    from math import gcd
    return gcd(abs(a[0] - b[0]), abs(a[1] - b[1])) + 1
