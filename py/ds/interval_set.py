from bisect import bisect_left, bisect_right

#遅い場合があるので、sorted_multiset.pyのIntervalSetを用いる

class IntervalSet:
    """
    区間を set で管理するテク（整数の集合を、互いに交わらない半開区間 [l, r) の列で持つ）
    重なる区間・隣接する区間（[1, 3) と [3, 5) など）は自動的に1つにまとめる。

    内部はソート済みリスト2本。1操作 O(log N + 変化した区間数) の二分探索に加えて
    リストの挿入・削除 O(N)（memmove なので区間数 2×10^5 程度までは十分速い）。

    s = IntervalSet()
    s.add(l, r)            # [l, r) を追加。新たに増えた要素数を返す
    s.remove(l, r)         # [l, r) を削除。減った要素数を返す
    s.add_point(x) / s.remove_point(x)
    x in s                 # x が含まれるか
    s.get(x)               # x を含む区間 (l, r)。無ければ None
    s.same(x, y)           # x と y が同じ区間に含まれるか
    s.mex(x=0)             # x 以上で、集合に含まれない最小の整数
    s.total                # 含まれる整数の個数（区間長の合計）
    len(s)                 # 区間の個数
    for l, r in s          # 区間を昇順に列挙

    使用例:
    """

    def __init__(self):
        self.L = []
        self.R = []
        self.total = 0

    def __len__(self):
        return len(self.L)

    def __iter__(self):
        return iter(zip(self.L, self.R))

    def __repr__(self):
        return "IntervalSet(" + str(list(self)) + ")"

    def get(self, x):
        L = self.L
        i = bisect_right(L, x) - 1
        if i >= 0 and x < self.R[i]:
            return L[i], self.R[i]
        return None

    def __contains__(self, x):
        i = bisect_right(self.L, x) - 1
        return i >= 0 and x < self.R[i]

    def same(self, x, y):
        i = bisect_right(self.L, x) - 1
        return i >= 0 and x < self.R[i] and self.L[i] <= y < self.R[i]

    def mex(self, x=0):
        i = bisect_right(self.L, x) - 1
        if i >= 0 and x < self.R[i]:
            return self.R[i]
        return x

    def add(self, l, r):
        if l >= r:
            return 0
        L = self.L
        R = self.R
        # 接しているものも含めて、[l, r) とまとめられる区間は添字 i 以上 j 未満
        i = bisect_left(R, l)
        j = bisect_right(L, r)
        removed = 0
        if i < j:
            if L[i] < l:
                l = L[i]
            if R[j - 1] > r:
                r = R[j - 1]
            for k in range(i, j):
                removed += R[k] - L[k]
        L[i:j] = [l]
        R[i:j] = [r]
        diff = (r - l) - removed
        self.total += diff
        return diff

    def remove(self, l, r):
        if l >= r:
            return 0
        L = self.L
        R = self.R
        # [l, r) と共通部分を持つ区間は添字 i 以上 j 未満
        i = bisect_right(R, l)
        j = bisect_left(L, r)
        if i >= j:
            return 0
        removed = 0
        for k in range(i, j):
            removed += R[k] - L[k]
        nl = []
        nr = []
        if L[i] < l:
            # 左にはみ出した部分は残す
            nl.append(L[i])
            nr.append(l)
            removed -= l - L[i]
        if R[j - 1] > r:
            nl.append(r)
            nr.append(R[j - 1])
            removed -= R[j - 1] - r
        L[i:j] = nl
        R[i:j] = nr
        self.total -= removed
        return removed

    def add_point(self, x):
        return self.add(x, x + 1)

    def remove_point(self, x):
        return self.remove(x, x + 1)
