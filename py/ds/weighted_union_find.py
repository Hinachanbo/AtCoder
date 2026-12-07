class WeightedUnionFind:
    """
    重み（ポテンシャル）付き Union-Find
    「weight[b] - weight[a] = w」という情報を追加していき、差を答える。各操作ならし O(α(N))

    uf = WeightedUnionFind(n)
    uf.merge(a, b, w)  # weight[b] - weight[a] = w を追加。
                       # 既存の情報と矛盾するなら False、矛盾しなければ True
    uf.same(a, b)      # 差が確定しているか
    uf.diff(a, b)      # weight[b] - weight[a]（same(a, b) が True のときのみ有効）
    uf.size(a)

    重みが mod 上の値・xor などのときは + - を書き換えて使う。

    使用例:
    """

    def __init__(self, n):
        self.n = n
        self.par = [-1] * n
        # pot[v] = weight[v] - weight[根]
        self.pot = [0] * n

    def leader(self, a):
        par = self.par
        pot = self.pot
        # 根までのパスを集めてから、根に近い側から順に付け替える
        path = []
        while par[a] >= 0:
            path.append(a)
            a = par[a]
        for v in reversed(path):
            pot[v] += pot[par[v]]
            par[v] = a
        return a

    def weight(self, a):
        self.leader(a)
        return self.pot[a]

    def merge(self, a, b, w):
        ra = self.leader(a)
        rb = self.leader(b)
        pot = self.pot
        if ra == rb:
            return pot[b] - pot[a] == w
        # weight[rb] - weight[ra] に直す
        w += pot[a] - pot[b]
        par = self.par
        if par[ra] > par[rb]:
            ra, rb = rb, ra
            w = -w
        par[ra] += par[rb]
        par[rb] = ra
        pot[rb] = w
        return True

    def same(self, a, b):
        return self.leader(a) == self.leader(b)

    def diff(self, a, b):
        self.leader(a)
        self.leader(b)
        return self.pot[b] - self.pot[a]

    def size(self, a):
        return -self.par[self.leader(a)]
