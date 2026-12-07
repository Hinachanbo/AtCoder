import random
from _load import load

m = load("ds/slope_trick")
random.seed(7)

D = 120  # 愚直は x in [-D, D] の関数表で持つ。[lo, hi] の範囲だけが正しい値
INF = float("inf")
for case in range(200):
    st = m.SlopeTrick()
    f = {x: 0 for x in range(-D, D + 1)}
    lo, hi = -D, D
    for _ in range(12):
        t = random.randrange(8)
        a = random.randrange(-8, 9)
        if t == 0:
            st.add_const(a)
            for x in f:
                f[x] += a
        elif t == 1:
            st.add_x_minus_a(a)
            for x in f:
                f[x] += max(x - a, 0)
        elif t == 2:
            st.add_a_minus_x(a)
            for x in f:
                f[x] += max(a - x, 0)
        elif t == 3:
            st.add_abs(a)
            for x in f:
                f[x] += abs(x - a)
        elif t == 4:
            # 折れ点はすべて [-44, 44]（⊂ [lo, hi]）にあり、その外側は単調なので有効範囲の端から見れば十分
            st.clear_right()
            g = {}
            best = INF
            for x in range(-D, D + 1):
                if x >= lo:
                    best = min(best, f[x])
                g[x] = best
            f = g
        elif t == 5:
            st.clear_left()
            g = {}
            best = INF
            for x in range(D, -D - 1, -1):
                if x <= hi:
                    best = min(best, f[x])
                g[x] = best
            f = g
        else:
            a = random.randrange(-3, 4)
            b = a if t == 6 else random.randrange(a, 4)
            if t == 6:
                st.shift(a)
            else:
                st.shift(a, b)
            g = {}
            for x in range(-D, D + 1):
                ys = [y for y in range(x - b, x - a + 1)]
                g[x] = min(f[y] for y in ys) if all(lo <= y <= hi for y in ys) else 0
            f = g
            lo += 3
            hi -= 3
        for x in range(lo, hi + 1):
            assert st.eval(x) == f[x], (case, t, x)
        mn, l, r = st.query()
        vals = [f[x] for x in range(lo, hi + 1)]
        assert mn == min(vals)
        arg = [x for x in range(lo, hi + 1) if f[x] == mn]
        assert (l if l > -st.INF else lo) <= arg[0] and arg[-1] <= (r if r < st.INF else hi)
        if l > -st.INF:
            assert arg[0] == l
        if r < st.INF:
            assert arg[-1] == r
print("ok")
