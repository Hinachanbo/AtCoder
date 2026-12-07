"""
オフラインの矩形クエリ集（走査 + BIT）
座標は任意の整数（内部で座標圧縮する）。矩形はすべて半開区間 [xl, xr) × [yl, yr)

static_rectangle_sum(points, queries)   静的な点集合に対する矩形和        O((N + Q) log N)
PointAddRectangleSum                    点加算 + 矩形和（時系列順・CDQ）  O((N + Q) log^2 (N + Q))
range_count_distinct(a, queries)        区間の種類数                      O((N + Q) log N)

オンラインで答える必要があるときは ds/range_tree.py（領域木）を使う。

使用例:
"""


def _rank(vals, keys):
    # 各 v in vals について bisect_left(keys, v) を返す（keys はソート済み）。
    # 個数が多いとき、1 個ずつ二分探索するより「整数に詰めてソート → マージ」の方が PyPy で速い。
    cnt = len(vals)
    sh = max(1, cnt.bit_length())
    mask = (1 << sh) - 1
    res = [0] * cnt
    p = 0
    nk = len(keys)
    for v in sorted([(vals[e] << sh) | e for e in range(cnt)]):
        x = v >> sh
        while p < nk and keys[p] < x:
            p += 1
        res[v & mask] = p
    return res


def static_rectangle_sum(points, queries):
    """
    points : [(x, y, w), ...]          重み w の点
    queries: [(xl, yl, xr, yr), ...]   xl <= x < xr かつ yl <= y < yr の点の重みの総和
    戻り値 : 各クエリの答えのリスト
    点の個数を数えたいときは w = 1 にする。
    """
    n = len(points)
    q = len(queries)
    px = [p[0] for p in points]
    # (x - 最小値) << sh | 番号 の整数にしてソートする（key 付きソートより速い）
    sh = max(1, n.bit_length())
    mn = min(px) if n else 0
    mask = (1 << sh) - 1
    order = [v & mask for v in sorted([((px[i] - mn) << sh) | i for i in range(n)])]
    sx = [px[i] for i in order]
    ys = sorted(set([p[1] for p in points]))
    m = len(ys)
    yid = {y: i + 1 for i, y in enumerate(ys)}
    # x の昇順に並べた点の BIT 上の位置と重み
    py = [0] * n
    pw = [0] * n
    for k in range(n):
        p = points[order[k]]
        py[k] = yid[p[1]]
        pw[k] = p[2]
    # 「x の小さい方から k 個の点を入れた時点」で答える質問を k ごとにまとめる（ソート不要）
    # 質問番号 * 2 + (右端なら 1)
    head = [-1] * (n + 1)
    nxt = [-1] * (2 * q)
    qx = [0] * (2 * q)
    qy = [0] * (2 * q)
    for i in range(q):
        xl, yl, xr, yr = queries[i]
        qx[2 * i] = xl
        qx[2 * i + 1] = xr
        qy[2 * i] = yl
        qy[2 * i + 1] = yr
    qy = _rank(qy, ys)
    qx = _rank(qx, sx)
    for e in range(2 * q):
        k = qx[e]
        nxt[e] = head[k]
        head[k] = e
    bit = [0] * (m + 1)
    ans = [0] * q
    for k in range(n + 1):
        e = head[k]
        while e >= 0:
            qi = e >> 1
            s = 0
            j = qy[e | 1]
            while j > 0:
                s += bit[j]
                j -= j & -j
            j = qy[e & -2]
            while j > 0:
                s -= bit[j]
                j -= j & -j
            if e & 1:
                ans[qi] += s
            else:
                ans[qi] -= s
            e = nxt[e]
        if k == n:
            break
        j = py[k]
        w = pw[k]
        while j <= m:
            bit[j] += w
            j += j & -j
    return ans


class PointAddRectangleSum:
    """
    点加算・矩形和（オフライン）
    操作を時系列順に登録し、最後に solve() でまとめて答える。

    pr = PointAddRectangleSum()
    pr.add(x, y, w)               # 点 (x, y) に w を加算
    pr.query(xl, yl, xr, yr)      # その時点での矩形和を質問（質問番号を返す）
    ans = pr.solve()              # 質問番号順の答えのリスト

    時刻について分割統治（CDQ）する。O(K log^2 K)（K = 操作数）
    PyPy で 加算 1e5 + 質問 1e5 が 1 秒強。
    """

    # この幅以下の時刻ブロックの中は愚直に数える（2 冪であること）
    BASE = 128

    def __init__(self):
        # kind 0: 加算 (x, y, w, -)        kind 1: 「x < X かつ yl <= y < yr の和」を sign 倍して質問 qid に足す
        self.kind = []
        self.xs = []
        self.a = []
        self.b = []
        self.c = []
        self.q = 0

    def add(self, x, y, w):
        self.kind.append(0)
        self.xs.append(x)
        self.a.append(y)
        self.b.append(w)
        self.c.append(0)

    def query(self, xl, yl, xr, yr):
        qid = self.q
        self.q += 1
        # 右端（+）と左端（-）の 2 つの prefix クエリに分ける
        for x, sg in ((xr, 0), (xl, 1)):
            self.kind.append(1)
            self.xs.append(x)
            self.a.append(yl)
            self.b.append(yr)
            self.c.append(qid * 2 + sg)
        return qid

    def solve(self):
        kind = self.kind
        xs = self.xs
        n = len(kind)
        ans = [0] * self.q
        if n == 0:
            return ans
        ys = sorted(set([self.a[i] for i in range(n) if kind[i] == 0]))
        m = len(ys)
        yid = {y: i + 1 for i, y in enumerate(ys)}
        # y 座標を圧縮しておく
        a = [0] * n
        b = [0] * n
        sa = self.a
        sb = self.b
        qi = [i for i in range(n) if kind[i]]
        nq = len(qi)
        rk = _rank([sa[i] for i in qi] + [sb[i] for i in qi], ys)
        for t in range(nq):
            a[qi[t]] = rk[t]
            b[qi[t]] = rk[nq + t]
        for i in range(n):
            if kind[i] == 0:
                a[i] = yid[sa[i]]
                b[i] = sb[i]
        c = self.c
        # x の昇順（同じ x では質問が先 = 「x 未満」の点だけが数えられる）に全操作を並べる
        xid = {x: i for i, x in enumerate(sorted(set(xs)))}
        key = [xid[xs[i]] * 2 + (1 - kind[i]) for i in range(n)]
        order = sorted(range(n), key=key.__getitem__)
        # 時刻を幅 B のブロックに切り、同じブロック内の (加算 → 質問) は愚直に数える
        B = self.BASE
        cx = []
        cy = []
        cw = []
        for i in range(n):
            if i % B == 0:
                cx = []
                cy = []
                cw = []
            if kind[i] == 0:
                cx.append(xs[i])
                cy.append(a[i])
                cw.append(b[i])
            elif cx:
                x = xs[i]
                lo = a[i]
                hi = b[i]
                s = 0
                for t in range(len(cx)):
                    if cx[t] < x and lo < cy[t] <= hi:
                        s += cw[t]
                if c[i] & 1:
                    ans[c[i] >> 1] -= s
                else:
                    ans[c[i] >> 1] += s
        if n <= B:
            return ans
        bit = [0] * (m + 1)
        # ブロックをまたぐ分は時刻の分割統治を大きい幅から順に行う。
        # order[l:r] は常に「時刻 l..r-1 の操作を x の昇順に並べたもの」になっていて、
        # 処理が済んだら前半・後半に安定に振り分けて次の段に渡す（各段でソートしない）。
        w = B
        while w * 2 < n:
            w *= 2
        while w >= B:
            for l in range(0, n - w, 2 * w):
                mid = l + w
                r = min(mid + w, n)
                left = []
                right = []
                used = []
                for i in order[l:r]:
                    if i < mid:
                        left.append(i)
                        if kind[i] == 0:
                            j = a[i]
                            v = b[i]
                            used.append(i)
                            while j <= m:
                                bit[j] += v
                                j += j & -j
                    else:
                        right.append(i)
                        if kind[i] and used:
                            s = 0
                            j = b[i]
                            while j > 0:
                                s += bit[j]
                                j -= j & -j
                            j = a[i]
                            while j > 0:
                                s -= bit[j]
                                j -= j & -j
                            if c[i] & 1:
                                ans[c[i] >> 1] -= s
                            else:
                                ans[c[i] >> 1] += s
                # BIT を元に戻す
                for i in used:
                    j = a[i]
                    v = b[i]
                    while j <= m:
                        bit[j] -= v
                        j += j & -j
                if w > B:
                    order[l:mid] = left
                    order[mid:r] = right
            w //= 2
        return ans


def range_count_distinct(a, queries):
    """
    区間の種類数（オフライン）
    a      : 配列（要素はハッシュ可能なら何でもよい）
    queries: [(l, r), ...]   a[l..r) に現れる値の種類数
    戻り値 : 各クエリの答えのリスト
    「各値について最後に現れた位置だけに 1 を立てる」BIT を右端の昇順に走査する。
    """
    n = len(a)
    q = len(queries)
    # 右端ごとにクエリをまとめる
    head = [-1] * (n + 1)
    nxt = [-1] * q
    for i, (l, r) in enumerate(queries):
        nxt[i] = head[r]
        head[r] = i
    bit = [0] * (n + 1)
    last = {}
    ans = [0] * q
    for r in range(n + 1):
        i = head[r]
        while i >= 0:
            # 位置 l 以上にある 1 の個数 = (立っている 1 の総数) - (l 未満の個数)
            s = 0
            j = queries[i][0]
            while j > 0:
                s += bit[j]
                j -= j & -j
            ans[i] = len(last) - s
            i = nxt[i]
        if r == n:
            break
        v = a[r]
        if v in last:
            j = last[v] + 1
            while j <= n:
                bit[j] -= 1
                j += j & -j
        last[v] = r
        j = r + 1
        while j <= n:
            bit[j] += 1
            j += j & -j
    return ans
