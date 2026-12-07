from bisect import bisect_left, bisect_right

"""
    座標圧縮  O(N log N)

    compress(a)           : (圧縮後のリスト, ソート済みの相異なる値のリスト) を返す
                            comp, vals = compress([30, 10, 30, 20]) -> comp = [1, 0, 1, 2], vals = [10, 20, 30]
                            元の値は vals[comp[i]]
    compress_many(a, b, ...) : 複数の列を同じ座標系で圧縮する。([圧縮後 a, 圧縮後 b, ...], vals) を返す
    Compress(値の集まり)  : 後から任意の値の位置を調べたいとき用
        c.vals            : ソート済みの相異なる値
        len(c)            : 相異なる値の個数
        c.index(x)        : x の圧縮後の番号（x は登録済みであること）
        c.lower(x)        : x 未満の値の種類数（= x 以上で最小の値の番号）。x は未登録でもよい
        c.upper(x)        : x 以下の値の種類数
        c[i]              : 番号 i の元の値

    使用例:
"""


def compress(a):
    vals = sorted(set(a))
    idx = {v: i for i, v in enumerate(vals)}
    return [idx[v] for v in a], vals


def compress_many(*lists):
    s = set()
    for a in lists:
        s.update(a)
    vals = sorted(s)
    idx = {v: i for i, v in enumerate(vals)}
    return [[idx[v] for v in a] for a in lists], vals


class Compress:
    def __init__(self, a=()):
        self.vals = sorted(set(a))
        self.idx = {v: i for i, v in enumerate(self.vals)}

    def __len__(self):
        return len(self.vals)

    def __getitem__(self, i):
        return self.vals[i]

    def index(self, x):
        return self.idx[x]

    def lower(self, x):
        return bisect_left(self.vals, x)

    def upper(self, x):
        return bisect_right(self.vals, x)
