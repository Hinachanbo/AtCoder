from bisect import bisect_left, bisect_right


class SortedMultiset:
    """
    順序付き多重集合（平方分割・バケット法）
    C++ の std::multiset の代わり。追加・削除・検索・k番目 がならし O(√N)（実測はかなり速い）

    s = SortedMultiset()          # または SortedMultiset(iterable)  O(N log N)
    s.add(x)                      # 追加
    s.discard(x)                  # 1個削除。削除できたら True
    x in s / len(s) / for x in s  # 昇順に列挙
    s.count(x)                    # x の個数
    s[k]                          # k番目（0-indexed、負の添字可）
    s.pop(k)                      # k番目を削除して返す（既定は末尾 = 最大値）
    s.lt(x) / s.le(x)             # x より小さい / x 以下 の最大要素（無ければ None）
    s.gt(x) / s.ge(x)             # x より大きい / x 以上 の最小要素（無ければ None）
    s.index(x)                    # x より小さい要素の個数
    s.index_right(x)              # x 以下の要素の個数

    重複を許さない版は SortedSet（下）

    使用例:
    """

    # バケット数 : バケット1個の要素数 ≒ 1 : BUCKET_RATIO になるように保つ
    BUCKET_RATIO = 16
    SPLIT_RATIO = 24

    def __init__(self, a=()):
        a = sorted(a)
        n = self.size = len(a)
        num = 1
        while num * num * self.BUCKET_RATIO < n:
            num += 1
        self.a = [a[n * i // num: n * (i + 1) // num] for i in range(num)] if n else []

    def __iter__(self):
        for b in self.a:
            for x in b:
                yield x

    def __reversed__(self):
        for b in reversed(self.a):
            for x in reversed(b):
                yield x

    def __len__(self):
        return self.size

    def __repr__(self):
        return self.__class__.__name__ + "(" + str(list(self)) + ")"

    def _position(self, x):
        # x が入るべき (バケット, バケット番号, バケット内の位置)
        a = self.a
        for i, b in enumerate(a):
            if x <= b[-1]:
                break
        return b, i, bisect_left(b, x)

    def __contains__(self, x):
        if self.size == 0:
            return False
        b, _, j = self._position(x)
        return j != len(b) and b[j] == x

    def count(self, x):
        return self.index_right(x) - self.index(x)

    def add(self, x):
        if self.size == 0:
            self.a = [[x]]
            self.size = 1
            return True
        b, i, j = self._position(x)
        b.insert(j, x)
        self.size += 1
        if len(b) > len(self.a) * self.SPLIT_RATIO:
            mid = len(b) >> 1
            self.a[i:i + 1] = [b[:mid], b[mid:]]
        return True

    def _pop(self, b, i, j):
        x = b.pop(j)
        self.size -= 1
        if not b:
            del self.a[i]
        return x

    def discard(self, x):
        if self.size == 0:
            return False
        b, i, j = self._position(x)
        if j == len(b) or b[j] != x:
            return False
        self._pop(b, i, j)
        return True

    def lt(self, x):
        for b in reversed(self.a):
            if b[0] < x:
                return b[bisect_left(b, x) - 1]
        return None

    def le(self, x):
        for b in reversed(self.a):
            if b[0] <= x:
                return b[bisect_right(b, x) - 1]
        return None

    def gt(self, x):
        for b in self.a:
            if b[-1] > x:
                return b[bisect_right(b, x)]
        return None

    def ge(self, x):
        for b in self.a:
            if b[-1] >= x:
                return b[bisect_left(b, x)]
        return None

    def __getitem__(self, k):
        if k < 0:
            for b in reversed(self.a):
                k += len(b)
                if k >= 0:
                    return b[k]
        else:
            for b in self.a:
                if k < len(b):
                    return b[k]
                k -= len(b)
        raise IndexError

    def pop(self, k=-1):
        if k < 0:
            for i in range(len(self.a) - 1, -1, -1):
                b = self.a[i]
                k += len(b)
                if k >= 0:
                    return self._pop(b, i, k)
        else:
            for i, b in enumerate(self.a):
                if k < len(b):
                    return self._pop(b, i, k)
                k -= len(b)
        raise IndexError

    def index(self, x):
        ans = 0
        for b in self.a:
            if b[-1] >= x:
                return ans + bisect_left(b, x)
            ans += len(b)
        return ans

    def index_right(self, x):
        ans = 0
        for b in self.a:
            if b[-1] > x:
                return ans + bisect_right(b, x)
            ans += len(b)
        return ans


class SortedSet(SortedMultiset):
    """
    順序付き集合（重複なし）。C++ の std::set の代わり。
    使い方は SortedMultiset と同じ。add(x) は既にあれば何もせず False を返す。
    """

    def __init__(self, a=()):
        super().__init__(set(a))

    def add(self, x):
        if self.size == 0:
            self.a = [[x]]
            self.size = 1
            return True
        b, i, j = self._position(x)
        if j != len(b) and b[j] == x:
            return False
        b.insert(j, x)
        self.size += 1
        if len(b) > len(self.a) * self.SPLIT_RATIO:
            mid = len(b) >> 1
            self.a[i:i + 1] = [b[:mid], b[mid:]]
        return True
