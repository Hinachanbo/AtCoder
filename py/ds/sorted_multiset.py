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

class IntervalSet:
    """
    区間を set で管理するテク（SortedSet 版）
    整数の集合を、互いに交わらない半開区間 [l, r) の集まりで持つ。

    interval_set.py（リスト版）と同じ使い方。内部を SortedSet + dict にしたので、
    互いに交わらない区間が大量に残るケースでも O(N^2) にならない。
    1操作 ならし O(√N × (1 + 変化した区間数))。

    merge_adjacent=True （既定）: 接している区間 ([1, 3) と [3, 5)) も1つにまとめる
    merge_adjacent=False        : 共有点がある区間だけまとめる（[1, 3) と [3, 5) は別のまま）
                                  → 「区間 = 連結成分」として使うとき
    s = IntervalSet()      # または IntervalSet(merge_adjacent=False)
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
    s.last_merged          # 直前の add で取り込んだ既存区間の個数

    使用例（ABC364 F Range Connect MST）:
        s = IntervalSet(merge_adjacent=False)
        for c, l, r in sorted(queries):          # l, r は 1-indexed の閉区間
            u = s.add(l, r + 1)                  # 新しく被覆された点の数
            ans += c * (s.last_merged + u)       # 交わった区間の数 + 未被覆の点の数
        ok = len(s) == 1 and s.total == N
    """

    def __init__(self, merge_adjacent=True):
        self.S = SortedSet()  # 区間の左端
        self.R = {}           # 左端 -> 右端
        self.total = 0
        self.merge_adjacent = merge_adjacent
        self.last_merged = 0

    def __len__(self):
        return len(self.S)

    def __iter__(self):
        R = self.R
        for l in self.S:
            yield l, R[l]

    def __repr__(self):
        return "IntervalSet(" + str(list(self)) + ")"

    def get(self, x):
        l = self.S.le(x)
        if l is not None and x < self.R[l]:
            return l, self.R[l]
        return None

    def __contains__(self, x):
        l = self.S.le(x)
        return l is not None and x < self.R[l]

    def same(self, x, y):
        l = self.S.le(x)
        if l is None:
            return False
        r = self.R[l]
        return x < r and l <= y < r

    def mex(self, x=0):
        # merge_adjacent=False だと区間が接していることがあるので、続く限りたどる
        S = self.S
        R = self.R
        while True:
            l = S.le(x)
            if l is None or R[l] <= x:
                return x
            x = R[l]

    def add(self, l, r):
        self.last_merged = 0
        if l >= r:
            return 0
        S = self.S
        R = self.R
        adj = self.merge_adjacent
        # まとめる最初の区間を探す
        a = S.le(l)
        if a is not None and (R[a] < l if adj else R[a] <= l):
            a = S.gt(a)
        elif a is None:
            a = S.ge(l)
        removed = 0
        merged = 0
        nl, nr = l, r
        while a is not None and (a <= r if adj else a < r):
            b = R.pop(a)
            S.discard(a)
            removed += b - a
            merged += 1
            if a < nl:
                nl = a
            if b > nr:
                nr = b
            a = S.gt(a)
        S.add(nl)
        R[nl] = nr
        diff = (nr - nl) - removed
        self.total += diff
        self.last_merged = merged
        return diff

    def remove(self, l, r):
        if l >= r:
            return 0
        S = self.S
        R = self.R
        # [l, r) と共通部分を持つ最初の区間を探す
        a = S.le(l)
        if a is not None and R[a] <= l:
            a = S.gt(a)
        elif a is None:
            a = S.ge(l)
        removed = 0
        keep = []
        while a is not None and a < r:
            b = R.pop(a)
            S.discard(a)
            removed += min(b, r) - max(a, l)
            if a < l:
                keep.append((a, l))   # 左にはみ出した部分は残す
            if b > r:
                keep.append((r, b))   # 右にはみ出した部分は残す
            a = S.gt(a)
        for x, y in keep:
            S.add(x)
            R[x] = y
        self.total -= removed
        return removed

    def add_point(self, x):
        return self.add(x, x + 1)

    def remove_point(self, x):
        return self.remove(x, x + 1)