class CumulativeSum2D:
    """
    2次元累積和  0-indexed・半開区間
    構築 O(HW)、クエリ O(1)

    cs = CumulativeSum2D(grid)       # grid[i][j]（H 行 W 列の数値の2次元リスト）
    cs.sum(i1, j1, i2, j2)           # i1 <= i < i2, j1 <= j < j2 の総和

    使用例:
    中央値の最小値を二部探索と2次元累積和で求める
    https://atcoder.jp/contests/abc203/submissions/81375007
    """

    def __init__(self, grid):
        h = len(grid)
        w = len(grid[0]) if h else 0
        self.h = h
        self.w = w
        w1 = w + 1
        self.w1 = w1
        # s[i * (w+1) + j] = 左上 i 行 j 列の総和（1次元に潰して持つ）
        s = [0] * ((h + 1) * w1)
        for i in range(h):
            row = grid[i]
            acc = 0
            base = (i + 1) * w1
            prev = i * w1
            for j in range(w):
                acc += row[j]
                s[base + j + 1] = s[prev + j + 1] + acc
        self.s = s

    def sum(self, i1, j1, i2, j2):
        s = self.s
        w1 = self.w1
        a = i1 * w1
        b = i2 * w1
        return s[b + j2] - s[b + j1] - s[a + j2] + s[a + j1]


class Imos2D:
    """
    2次元 imos 法  0-indexed・半開区間
    長方形への一様加算を O(1) でためておき、最後に build() でまとめて反映 O(HW)

    im = Imos2D(h, w)
    im.add(i1, j1, i2, j2, x)        # i1 <= i < i2, j1 <= j < j2 の各マスに +x
    grid = im.build()                # 反映後の H×W の2次元リスト
    """

    def __init__(self, h, w):
        self.h = h
        self.w = w
        self.w1 = w + 1
        self.d = [0] * ((h + 1) * (w + 1))

    def add(self, i1, j1, i2, j2, x=1):
        d = self.d
        w1 = self.w1
        a = i1 * w1
        b = i2 * w1
        d[a + j1] += x
        d[a + j2] -= x
        d[b + j1] -= x
        d[b + j2] += x

    def build(self):
        h = self.h
        w = self.w
        w1 = self.w1
        d = self.d
        res = []
        prev = [0] * w
        for i in range(h):
            base = i * w1
            acc = 0
            row = [0] * w
            for j in range(w):
                acc += d[base + j]
                row[j] = prev[j] + acc
            res.append(row)
            prev = row
        return res
