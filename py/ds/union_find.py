class UnionFind:
    """
    Union-Find（素集合データ構造）
    経路圧縮 + union by size。各操作ならし O(α(N))

    uf = UnionFind(n)
    uf.merge(a, b)   # 併合。新たに繋がったら True
    uf.same(a, b)    # 同じ連結成分か
    uf.leader(a)     # 代表元
    uf.size(a)       # a を含む連結成分のサイズ
    uf.count         # 連結成分の個数
    uf.groups()      # 連結成分ごとの頂点リスト  O(N)

    使用例:
    ABC287-C Path Graph? https://atcoder.jp/contests/abc287/submissions/81377017
    """

    def __init__(self, n):
        self.n = n
        self.count = n
        # 根なら -(サイズ)、そうでなければ親の番号
        self.par = [-1] * n

    def leader(self, a):
        par = self.par
        r = a
        while par[r] >= 0:
            r = par[r]
        while par[a] >= 0:
            par[a], a = r, par[a]
        return r

    def merge(self, a, b):
        par = self.par
        a = self.leader(a)
        b = self.leader(b)
        if a == b:
            return False
        if par[a] > par[b]:
            a, b = b, a
        par[a] += par[b]
        par[b] = a
        self.count -= 1
        return True

    def same(self, a, b):
        return self.leader(a) == self.leader(b)

    def size(self, a):
        return -self.par[self.leader(a)]

    def groups(self):
        res = [[] for _ in range(self.n)]
        for i in range(self.n):
            res[self.leader(i)].append(i)
        return [g for g in res if g]
