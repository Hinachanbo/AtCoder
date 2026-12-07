from heapq import heappop, heappush


class RemovableHeap:
    """
    削除可能ヒープ（最小値を取り出す。遅延削除方式）
    各操作ならし O(log N)

    h = RemovableHeap()        # または RemovableHeap(iterable)
    h.push(x)
    h.remove(x)                # x を1個削除。x が入っていること（入っていない値を消すと壊れる）
    h.top()                    # 最小値（空なら None）
    h.pop()                    # 最小値を取り出す
    len(h)

    最大値が欲しいときは -x を入れる。最小・最大の両方が欲しいときは DoubleEndedHeap（下）

    使用例:
    """

    def __init__(self, a=()):
        self.h = sorted(a)
        self.d = []
        self.size = len(self.h)

    def __len__(self):
        return self.size

    def _clean(self):
        h = self.h
        d = self.d
        while d and h[0] == d[0]:
            heappop(h)
            heappop(d)

    def push(self, x):
        heappush(self.h, x)
        self.size += 1

    def remove(self, x):
        heappush(self.d, x)
        self.size -= 1

    def top(self):
        if self.size == 0:
            return None
        self._clean()
        return self.h[0]

    def pop(self):
        self._clean()
        self.size -= 1
        return heappop(self.h)


class DoubleEndedHeap:
    """
    両端優先度付きキュー（最小値・最大値の両方を取り出せる。任意の値の削除も可）
    各操作ならし O(log N)。値はハッシュ可能であること。

    h = DoubleEndedHeap()      # または DoubleEndedHeap(iterable)
    h.push(x)
    h.remove(x)                # x を1個削除。削除できたら True（無ければ False）
    h.count(x) / x in h
    h.min() / h.max()          # 空なら None
    h.pop_min() / h.pop_max()
    len(h)

    数値以外（タプルなど）を入れると最大側の符号反転ができないので、数値のみ対応。
    """

    def __init__(self, a=()):
        self.lo = []
        self.hi = []
        self.cnt = {}
        self.del_lo = {}
        self.del_hi = {}
        self.size = 0
        for x in a:
            self.push(x)

    def __len__(self):
        return self.size

    def __contains__(self, x):
        return self.cnt.get(x, 0) > 0

    def count(self, x):
        return self.cnt.get(x, 0)

    def push(self, x):
        heappush(self.lo, x)
        heappush(self.hi, -x)
        self.cnt[x] = self.cnt.get(x, 0) + 1
        self.size += 1

    def remove(self, x):
        c = self.cnt.get(x, 0)
        if c == 0:
            return False
        self.cnt[x] = c - 1
        self.del_lo[x] = self.del_lo.get(x, 0) + 1
        self.del_hi[x] = self.del_hi.get(x, 0) + 1
        self.size -= 1
        return True

    def _clean_lo(self):
        lo = self.lo
        d = self.del_lo
        while lo:
            c = d.get(lo[0], 0)
            if c == 0:
                break
            d[lo[0]] = c - 1
            heappop(lo)

    def _clean_hi(self):
        hi = self.hi
        d = self.del_hi
        while hi:
            c = d.get(-hi[0], 0)
            if c == 0:
                break
            d[-hi[0]] = c - 1
            heappop(hi)

    def min(self):
        if self.size == 0:
            return None
        self._clean_lo()
        return self.lo[0]

    def max(self):
        if self.size == 0:
            return None
        self._clean_hi()
        return -self.hi[0]

    def pop_min(self):
        self._clean_lo()
        x = heappop(self.lo)
        self.cnt[x] -= 1
        self.del_hi[x] = self.del_hi.get(x, 0) + 1
        self.size -= 1
        return x

    def pop_max(self):
        self._clean_hi()
        x = -heappop(self.hi)
        self.cnt[x] -= 1
        self.del_lo[x] = self.del_lo.get(x, 0) + 1
        self.size -= 1
        return x
